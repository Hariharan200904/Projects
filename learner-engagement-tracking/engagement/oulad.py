"""Load one course from the Open University Learning Analytics Dataset (OULAD)."""

from pathlib import Path

import pandas as pd

from .features import CourseData

FORUM = {"forumng"}
QUIZ = {"quiz", "externalquiz"}
KEYS = ["code_module", "code_presentation"]


def _one_course(frame, module, presentation):
    chosen = (frame["code_module"] == module) & (frame["code_presentation"] == presentation)
    return frame[chosen]


def load_oulad(folder, module="FFF", presentation="2014J", n_weeks=None):
    """Read the OULAD CSV files in `folder` and return a CourseData object.

    Learners who left before the course started are not included. OULAD counts
    clicks, not messages, so forum_clicks means clicks in the forum.
    """
    folder = Path(folder)
    info = _one_course(pd.read_csv(folder / "studentInfo.csv"), module, presentation)
    if info.empty:
        raise ValueError(f"No learners found for {module} {presentation}")
    registration = _one_course(pd.read_csv(folder / "studentRegistration.csv"), module, presentation)
    courses = _one_course(pd.read_csv(folder / "courses.csv"), module, presentation)
    sites = _one_course(pd.read_csv(folder / "vle.csv"), module, presentation)

    learners = info.set_index("id_student")[["final_result"]].join(
        registration.set_index("id_student")["date_unregistration"]
    )
    learners = learners[~(learners["date_unregistration"] <= 0)]
    learners = pd.DataFrame(
        {
            "withdrawal_day": learners["date_unregistration"],
            "poor_outcome": learners["final_result"].isin(["Fail", "Withdrawn"]),
        }
    ).rename_axis("learner")

    # studentVle.csv has over ten million rows, so read it in parts.
    parts = [
        _one_course(part, module, presentation)
        for part in pd.read_csv(folder / "studentVle.csv", chunksize=1_000_000)
    ]
    clicks = pd.concat(parts)
    clicks = clicks[clicks["id_student"].isin(learners.index)]
    kind = clicks["id_site"].map(sites.set_index("id_site")["activity_type"])
    logs = pd.DataFrame(
        {
            "learner": clicks["id_student"],
            "day": clicks["date"],
            "kind": kind.map(lambda k: "forum" if k in FORUM else "quiz" if k in QUIZ else "content"),
            "resource": clicks["id_site"],
            "clicks": clicks["sum_click"],
        }
    )
    weeks = n_weeks or int(courses["module_presentation_length"].iloc[0]) // 7
    return CourseData(logs, learners, weeks, f"OULAD {module} {presentation}")
