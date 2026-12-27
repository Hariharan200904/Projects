"""Step 4: warn when a learner is likely to disengage in the next two weeks."""

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, precision_score, recall_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from .features import history_features
from .survival import RUN_LENGTH, first_disengaged_week, state_grid

HORIZON = 2


def warning_rows(weekly, states, horizon=HORIZON):
    """Build the learning table: features of weeks 1 to t, and what happens next.

    A learner is included at week t if they are not in the disengaged state that
    week and have not had a disengaged run before. The label is True when their
    first run starts in week t+1 to t+horizon. Weeks too close to the end, where
    the label cannot be known yet, are left out.
    """
    survival = first_disengaged_week(states)
    rows = history_features(weekly)
    learner = rows.index.get_level_values("learner")
    week = rows.index.get_level_values("week")
    onset = survival["duration"].where(survival["event"]).reindex(learner).to_numpy()

    n_weeks = state_grid(states).shape[1]
    known = week + label_delay(horizon) <= n_weeks
    at_risk = (states.reindex(rows.index) != "disengaged").to_numpy() & ~(onset <= week)
    keep = known & at_risk
    label = pd.Series((onset > week) & (onset <= week + horizon), index=rows.index, name="label")
    return rows[keep], label[keep]


def label_delay(horizon=HORIZON):
    """Weeks we must wait after week t before the label for week t is certain."""
    return horizon + RUN_LENGTH - 1


def make_models(seed=42):
    return {
        "Random Forest": RandomForestClassifier(
            n_estimators=300, min_samples_leaf=10, class_weight="balanced_subsample",
            random_state=seed, n_jobs=-1,
        ),
        "Decision tree": DecisionTreeClassifier(
            max_depth=4, min_samples_leaf=20, class_weight="balanced", random_state=seed
        ),
        "Logistic Regression": make_pipeline(
            StandardScaler(), LogisticRegression(class_weight="balanced", max_iter=2000)
        ),
    }


def split_by_learner_and_time(rows, labels, test_learners, cutoff):
    """Train on some learners up to `cutoff`; test on other learners after it.

    Training weeks stop early enough that every training label was already
    known at the cutoff.
    """
    learner = rows.index.get_level_values("learner")
    week = rows.index.get_level_values("week")
    in_test = learner.isin(test_learners)
    train = ~in_test & (week + label_delay() <= cutoff)
    test = in_test & (week > cutoff)
    return (rows[train], labels[train]), (rows[test], labels[test])


def score(labels, risk):
    """Judge warnings by the at-risk group, not by accuracy."""
    flagged = risk >= 0.5
    return {
        "recall": recall_score(labels, flagged, zero_division=0),
        "precision": precision_score(labels, flagged, zero_division=0),
        "average_precision": average_precision_score(labels, risk),
        "roc_auc": roc_auc_score(labels, risk),
        "share_flagged": flagged.mean(),
    }


def explain(row, typical, importance, top=2):
    """Short reason for one warning.

    Picks the features that matter most to the forest and where this learner is
    furthest below the typical learner. It is a guide to what to check, not a
    causal explanation.
    """
    text = {
        "clicks_now": "few clicks this week",
        "active_days_now": "few active days this week",
        "forum_clicks_now": "no or little forum activity this week",
        "quiz_clicks_now": "no or little quiz activity this week",
        "resources_viewed_now": "few resources opened this week",
        "clicks_average": "low clicks so far",
        "active_days_average": "few active days per week so far",
        "forum_clicks_average": "little forum activity so far",
        "quiz_clicks_average": "little quiz activity so far",
        "resources_viewed_average": "few resources opened so far",
        "clicks_change": "clicks fell from last week",
        "active_days_change": "active days fell from last week",
        "resources_viewed_change": "resources opened fell from last week",
    }
    columns = list(text)
    middle, spread = typical.loc["50%", columns], typical.loc["std", columns].replace(0, 1)
    gap = ((middle - row[columns]) / spread).clip(lower=0)
    change = [c for c in columns if c.endswith("_change")]
    gap[change] = gap[change].where(row[change] < 0, 0)
    ranked = (gap * importance[columns]).sort_values(ascending=False)
    reasons = [text[c] for c in ranked.index[:top] if ranked[c] > 0]
    return " and ".join(reasons) or "no single clear sign"
