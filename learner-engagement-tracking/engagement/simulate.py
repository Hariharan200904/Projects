"""Simulated LMS logs, so the project runs without downloading anything.

The patterns are invented. Results on this data only show that the code works;
they say nothing about real students.
"""

import numpy as np
import pandas as pd

from .features import CourseData

# Share of learners following each pattern, and their chance of a poor outcome.
PATTERNS = {
    "steady": (0.40, 0.08),
    "observer": (0.30, 0.20),
    "fader": (0.20, 0.65),
    "recoverer": (0.10, 0.25),
}


def _weekly_level(pattern, n_weeks, rng):
    """Expected activity (0 to 1) in each week for one learner."""
    weeks = np.arange(1, n_weeks + 1)
    if pattern == "steady":
        level = np.full(n_weeks, rng.uniform(0.6, 1.0))
    elif pattern == "observer":
        level = np.full(n_weeks, rng.uniform(0.25, 0.45))
    elif pattern == "fader":
        midpoint = rng.uniform(3, n_weeks)
        level = rng.uniform(0.5, 0.9) / (1 + np.exp(1.2 * (weeks - midpoint)))
    else:  # recoverer: a dip in the middle of the course
        centre = rng.uniform(4, n_weeks - 2)
        level = 0.7 - 0.6 * np.exp(-((weeks - centre) ** 2) / 3)
    return np.clip(level + rng.normal(0, 0.08, n_weeks), 0, 1)


def simulate_course(n_learners=400, n_weeks=12, seed=42):
    """Return a CourseData object with invented learners."""
    rng = np.random.default_rng(seed)
    names = list(PATTERNS)
    shares = [PATTERNS[p][0] for p in names]
    logs, learners = [], []

    for learner in range(1, n_learners + 1):
        pattern = rng.choice(names, p=shares)
        level = _weekly_level(pattern, n_weeks, rng)
        posts_often = pattern != "observer"
        poor_outcome = rng.random() < PATTERNS[pattern][1]

        # Some learners with a poor outcome leave before the course ends.
        withdrawal_day = np.nan
        if poor_outcome and rng.random() < 0.6:
            withdrawal_day = int(rng.integers(5 * 7, n_weeks * 7))

        for week in range(n_weeks):
            for day in range(week * 7, week * 7 + 7):
                if day >= withdrawal_day or rng.random() > level[week]:
                    continue
                rate = 4 + 20 * level[week]
                for resource in rng.integers(0, 40, 1 + rng.poisson(2 * level[week])):
                    logs.append((learner, day, "content", f"r{resource}", 1 + rng.poisson(rate / 2)))
                if posts_often and rng.random() < 0.35 * level[week]:
                    logs.append((learner, day, "forum", "forum", 1 + rng.poisson(2)))
                if rng.random() < 0.25 * level[week]:
                    logs.append((learner, day, "quiz", f"q{week}", 1 + rng.poisson(4)))

        learners.append((learner, withdrawal_day, poor_outcome))

    return CourseData(
        logs=pd.DataFrame(logs, columns=["learner", "day", "kind", "resource", "clicks"]),
        learners=pd.DataFrame(learners, columns=["learner", "withdrawal_day", "poor_outcome"]).set_index("learner"),
        n_weeks=n_weeks,
        name="simulated course",
    )
