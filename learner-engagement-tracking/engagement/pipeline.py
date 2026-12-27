"""Run all four steps on one course and save the results."""

from pathlib import Path

import numpy as np
import pandas as pd

from . import plots, survival, warning
from .features import weekly_features
from .states import StateModel, compare_cluster_counts, hierarchical_agreement


def run(course, out_dir, seed=42, test_share=0.3):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    cutoff = course.n_weeks // 2

    # Step 1
    weekly = weekly_features(course)

    # Learners are split first. The states used to judge the warnings are fitted
    # only on training learners and weeks up to the cutoff.
    rng = np.random.default_rng(seed)
    ids = course.learners.index.to_numpy()
    test_learners = rng.choice(ids, int(len(ids) * test_share), replace=False)
    learner = weekly.index.get_level_values("learner")
    week = weekly.index.get_level_values("week")
    past = weekly[~learner.isin(test_learners) & (week <= cutoff)]

    # Step 2. For describing the course, one model is fitted on all learner-weeks.
    model = StateModel(seed).fit(weekly)
    states = model.predict(weekly)
    centres = weekly.groupby(states).mean().round(2)
    centres["share_of_weeks"] = states.value_counts(normalize=True).round(3)

    # Step 3
    times = survival.first_disengaged_week(states)
    used_forum, p_value = survival.compare_week_one_forum(times, weekly)
    hazards = survival.early_signs(times, weekly)
    outcomes = survival.check_against_outcomes(states, course.learners, cutoff)

    # Step 4
    past_states = StateModel(seed).fit(past).predict(weekly)
    rows, labels = warning.warning_rows(weekly, past_states)
    (x_train, y_train), (x_test, y_test) = warning.split_by_learner_and_time(
        rows, labels, test_learners, cutoff
    )
    scores = {}
    for name, classifier in warning.make_models(seed).items():
        classifier.fit(x_train, y_train)
        scores[name] = warning.score(y_test, classifier.predict_proba(x_test)[:, 1])
        if name == "Random Forest":
            forest = classifier
    # Simple rule to beat: clicks at least halved since last week.
    previous = x_test["clicks_now"] - x_test["clicks_change"]
    halved = (x_test["clicks_now"] <= previous / 2) & (previous > 0)
    scores["Rule: clicks halved"] = warning.score(y_test, halved.astype(float))
    scores = pd.DataFrame(scores).T.rename_axis("model")

    importance = pd.Series(forest.feature_importances_, index=x_train.columns)
    risk = pd.Series(forest.predict_proba(x_test)[:, 1], index=x_test.index, name="risk")
    typical = x_train.describe()
    first = risk.groupby(level="learner").idxmax()
    top = risk.loc[first].sort_values(ascending=False).head(10)
    examples = top.round(2).reset_index()
    examples["reason"] = [warning.explain(x_test.loc[i], typical, importance) for i in top.index]
    examples["disengaged_in_next_2_weeks"] = y_test.loc[top.index].to_numpy()

    # Save everything
    plots.plot_states(states, course.name, out / "weekly_states.png")
    plots.plot_survival(times, used_forum, course.name, out / "survival.png")
    plots.plot_importance(importance, course.name, out / "importance.png")

    sections = {
        "Engagement states (average week in each state)": centres,
        "Choosing the number of clusters": compare_cluster_counts(weekly, seed=seed).round(3),
        "Early disengagement and final outcome": outcomes.round(3),
        "Week 1 signs of later disengagement (Cox model)": hazards.round(3).assign(
            p=["<0.001" if p < 0.001 else f"{p:.3f}" for p in hazards["p"]]
        ),
        "Early warning on unseen learners in later weeks": scores.round(3),
        "Highest-risk examples": examples.set_index("learner"),
    }
    agreement = hierarchical_agreement(model, weekly, seed=seed)
    lines = [
        f"# Results: {course.name}",
        "",
        f"- Learners: {len(ids)}, weeks: {course.n_weeks}",
        f"- Learners who disengaged (two weeks in a row): {times['event'].mean():.1%}",
        f"- Agreement with hierarchical clustering (adjusted Rand index): {agreement:.2f}",
        f"- Log-rank test, forum use in week 1: p = {p_value:.2g}",
        f"- Warning test: {len(y_test)} learner-weeks after week {cutoff}, "
        f"{y_test.mean():.1%} followed by disengagement within two weeks",
    ]
    for heading, table in sections.items():
        lines += ["", f"## {heading}", "", _markdown(table)]
    (out / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return sections


def _markdown(table):
    table = table.reset_index()
    rows = [table.columns.astype(str), ["---"] * table.shape[1], *table.astype(str).to_numpy()]
    return "\n".join("| " + " | ".join(row) + " |" for row in rows)
