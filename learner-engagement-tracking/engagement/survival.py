"""Step 3: how long does a learner stay out of the disengaged state?"""

import numpy as np
import pandas as pd
from lifelines import CoxPHFitter
from lifelines.statistics import logrank_test

RUN_LENGTH = 2  # weeks in a row needed before we call it disengagement


def state_grid(states):
    """One row per learner, one column per week."""
    return states.unstack("week")


def first_disengaged_week(states, run_length=RUN_LENGTH):
    """Return duration and event for each learner.

    event is True when the learner has `run_length` disengaged weeks in a row,
    and duration is the first week of that run. Other learners are censored at
    the last week in which a run could still have started.
    """
    down = (state_grid(states) == "disengaged").to_numpy()
    n_weeks = down.shape[1]
    last_start = n_weeks - run_length + 1
    starts = np.stack([down[:, i : i + run_length].all(axis=1) for i in range(last_start)], axis=1)
    event = starts.any(axis=1)
    duration = np.where(event, starts.argmax(axis=1) + 1, last_start)
    index = state_grid(states).index
    return pd.DataFrame({"duration": duration, "event": event}, index=index)


def after_week_one(survival):
    """Learners still engaged after week 1, with time counted from there.

    Week 1 activity is used to explain what happens later, so learners who are
    already disengaged in week 1 must be left out.
    """
    later = survival[survival["duration"] > 1].copy()
    later["duration"] -= 1
    return later


def compare_week_one_forum(survival, weekly):
    """Log-rank test: used the forum in week 1 or not."""
    later = after_week_one(survival)
    used = weekly.xs(1, level="week")["forum_clicks"].reindex(later.index) > 0
    a, b = later[used], later[~used]
    test = logrank_test(a["duration"], b["duration"], a["event"], b["event"])
    return used, float(test.p_value)


def early_signs(survival, weekly, columns=("active_days", "forum_clicks", "quiz_clicks")):
    """Cox model: hazard ratio for one standard deviation more of each week 1 feature."""
    later = after_week_one(survival)
    week_one = np.log1p(weekly.xs(1, level="week")[list(columns)].reindex(later.index))
    week_one = week_one.loc[:, week_one.std() > 0]
    table = ((week_one - week_one.mean()) / week_one.std()).join(later)
    model = CoxPHFitter().fit(table, duration_col="duration", event_col="event")
    out = model.summary[["exp(coef)", "exp(coef) lower 95%", "exp(coef) upper 95%", "p"]]
    return out.set_axis(["hazard_ratio", "lower_95", "upper_95", "p"], axis=1)


def check_against_outcomes(states, learners, week):
    """Do learners who disengage early do worse later?

    Only learners still registered at the end of `week` are compared, so leaving
    the course cannot itself cause the early disengagement.
    """
    upto = states[states.index.get_level_values("week") <= week]
    early = first_disengaged_week(upto)["event"]
    still_here = ~(learners["withdrawal_day"] < week * 7)
    kept = learners[still_here]
    groups = early.reindex(kept.index).map({True: "disengaged early", False: "not disengaged early"})
    groups = groups.rename("group")
    return kept.groupby(groups)["poor_outcome"].agg(learners="size", poor_outcome_rate="mean")
