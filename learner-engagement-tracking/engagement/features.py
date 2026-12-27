"""Step 1: turn raw click logs into one row per learner per week."""

from dataclasses import dataclass

import numpy as np
import pandas as pd

FEATURES = ["clicks", "active_days", "forum_clicks", "quiz_clicks", "resources_viewed"]


@dataclass
class CourseData:
    """One course.

    logs:     learner, day (0 = course start), kind ("content", "forum" or "quiz"),
              resource, clicks
    learners: indexed by learner, with withdrawal_day (NaN if they stayed) and
              poor_outcome (True for fail or withdrawal)
    """

    logs: pd.DataFrame
    learners: pd.DataFrame
    n_weeks: int
    name: str


def weekly_features(course):
    """Return a table indexed by (learner, week) with the columns in FEATURES.

    Every learner gets a row for every week. A week without clicks is a row of
    zeros, because silence is the signal we are looking for.
    """
    last_day = course.n_weeks * 7
    logs = course.logs[course.logs["day"].between(0, last_day - 1)].copy()
    logs["week"] = logs["day"] // 7 + 1
    keys = ["learner", "week"]
    grouped = logs.groupby(keys)

    table = pd.DataFrame(
        {
            "clicks": grouped["clicks"].sum(),
            "active_days": grouped["day"].nunique(),
            "forum_clicks": logs[logs["kind"] == "forum"].groupby(keys)["clicks"].sum(),
            "quiz_clicks": logs[logs["kind"] == "quiz"].groupby(keys)["clicks"].sum(),
            "resources_viewed": grouped["resource"].nunique(),
        }
    )
    full_index = pd.MultiIndex.from_product(
        [course.learners.index, range(1, course.n_weeks + 1)], names=keys
    )
    return table.reindex(full_index).fillna(0).astype(float)[FEATURES]


def history_features(weekly):
    """Describe weeks 1 to t for each learner and week t.

    Nothing here looks ahead: the row for week t is the same whether or not
    later weeks exist. The week number itself is left out, because the warning
    models are tested on later weeks than any they were trained on.
    """
    by_learner = weekly.groupby(level="learner")
    now = weekly.add_suffix("_now")
    average = by_learner.expanding().mean().droplevel(0).add_suffix("_average")
    change = by_learner.diff().fillna(0).add_suffix("_change")

    week = pd.Series(weekly.index.get_level_values("week"), index=weekly.index)
    last_active = week.where(weekly["clicks"] > 0).groupby(level="learner").ffill().fillna(0)
    out = pd.concat([now, average.reindex(weekly.index), change], axis=1)
    out["weeks_since_active"] = week - last_active
    return out.astype(float)


def to_log_scale(weekly):
    """Shrink large counts so a few very active learners do not dominate."""
    return np.log1p(weekly)
