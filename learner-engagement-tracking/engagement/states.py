"""Step 2: PCA and K-Means place each learner-week in an engagement state."""

import pandas as pd
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .features import to_log_scale

STATES = ["active", "observer", "disengaged"]


class StateModel:
    """Fitted once on all learner-weeks, so a state means the same in every week."""

    def __init__(self, seed=42):
        self.reduce = make_pipeline(StandardScaler(), PCA(n_components=0.9, svd_solver="full"))
        self.kmeans = KMeans(n_clusters=len(STATES), n_init=10, random_state=seed)

    def fit(self, weekly):
        labels = self.kmeans.fit_predict(self.reduce.fit_transform(to_log_scale(weekly)))
        # Name the clusters by average activity, from most to least active.
        scaled = self.reduce[0].transform(to_log_scale(weekly))
        activity = pd.Series(scaled.mean(axis=1)).groupby(labels).mean()
        order = activity.sort_values(ascending=False).index
        self.names = dict(zip(order, STATES))
        return self

    def predict(self, weekly):
        labels = self.kmeans.predict(self.reduce.transform(to_log_scale(weekly)))
        return pd.Series(labels, index=weekly.index, name="state").map(self.names)


def compare_cluster_counts(weekly, counts=range(2, 7), sample=3000, seed=42):
    """Elbow (inertia) and silhouette score for several numbers of clusters."""
    points = StateModel(seed).reduce.fit_transform(to_log_scale(weekly))
    rows = []
    for k in counts:
        model = KMeans(n_clusters=k, n_init=10, random_state=seed).fit(points)
        score = silhouette_score(
            points, model.labels_, sample_size=min(sample, len(points)), random_state=seed
        )
        rows.append({"clusters": k, "inertia": model.inertia_, "silhouette": score})
    return pd.DataFrame(rows).set_index("clusters")


def hierarchical_agreement(model, weekly, sample=3000, seed=42):
    """Cross-check: adjusted Rand index against hierarchical clustering (1 = same)."""
    part = weekly.sample(min(sample, len(weekly)), random_state=seed)
    points = model.reduce.transform(to_log_scale(part))
    other = AgglomerativeClustering(n_clusters=len(STATES)).fit_predict(points)
    return adjusted_rand_score(model.predict(part), other)
