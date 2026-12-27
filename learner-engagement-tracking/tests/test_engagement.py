import numpy as np
import pandas as pd
import pytest

from engagement.features import CourseData, history_features, weekly_features
from engagement.oulad import load_oulad
from engagement.pipeline import run
from engagement.simulate import simulate_course
from engagement.states import StateModel
from engagement.survival import first_disengaged_week
from engagement.warning import split_by_learner_and_time, warning_rows


def make_states(**sequences):
    names = {"A": "active", "O": "observer", "D": "disengaged"}
    data = {
        (learner, week): names[letter]
        for learner, letters in sequences.items()
        for week, letter in enumerate(letters, start=1)
    }
    states = pd.Series(data, name="state")
    states.index.names = ["learner", "week"]
    return states


def test_weekly_features_count_correctly_and_keep_silent_weeks():
    logs = pd.DataFrame(
        [(1, 0, "content", "a", 5), (1, 0, "forum", "f", 2), (1, 6, "quiz", "q", 3), (1, 7, "content", "a", 1),
         (1, -3, "content", "a", 99), (1, 21, "content", "a", 99)],
        columns=["learner", "day", "kind", "resource", "clicks"],
    )
    learners = pd.DataFrame({"withdrawal_day": np.nan, "poor_outcome": False}, index=[1, 2])
    table = weekly_features(CourseData(logs, learners, 3, "test"))
    assert table.loc[(1, 1)].tolist() == [10, 2, 2, 3, 3]
    assert table.loc[(1, 2)].tolist() == [1, 1, 0, 0, 1]
    assert table.loc[(1, 3)].sum() == 0
    assert table.loc[2].to_numpy().sum() == 0 and len(table) == 6


def test_history_never_uses_later_weeks():
    weekly = weekly_features(simulate_course(n_learners=20, seed=1))
    week = weekly.index.get_level_values("week")
    full = history_features(weekly)
    short = history_features(weekly[week <= 5])
    pd.testing.assert_frame_equal(full[week <= 5], short)


def test_first_disengaged_week_and_censoring():
    result = first_disengaged_week(make_states(a="AADDA", b="ADADA", c="DDAAA", d="AAAAD", e="AAADD"))
    assert result["event"].to_dict() == {"a": True, "b": False, "c": True, "d": False, "e": True}
    assert result["duration"].to_dict() == {"a": 3, "b": 4, "c": 1, "d": 4, "e": 4}


def test_warning_labels_look_exactly_two_weeks_ahead():
    states = make_states(a="AAAADDAA", b="AAAAAAAA")
    weekly = pd.DataFrame(1.0, index=states.index, columns=["clicks", "active_days", "forum_clicks", "quiz_clicks", "resources_viewed"])
    _, labels = warning_rows(weekly, states)
    assert labels.loc["a"].to_dict() == {1: False, 2: False, 3: True, 4: True}
    assert labels.loc["b"].to_dict() == {week: False for week in range(1, 6)}


def test_split_separates_learners_and_time():
    course = simulate_course(n_learners=60, seed=2)
    weekly = weekly_features(course)
    rows, labels = warning_rows(weekly, StateModel().fit(weekly).predict(weekly))
    (train, _), (test, _) = split_by_learner_and_time(rows, labels, list(range(1, 21)), cutoff=6)
    assert not set(train.index.get_level_values(0)) & set(test.index.get_level_values(0))
    assert train.index.get_level_values(1).max() <= 3 and test.index.get_level_values(1).min() == 7


def test_states_are_ordered_by_activity():
    weekly = weekly_features(simulate_course(n_learners=80, seed=3))
    clicks = weekly["clicks"].groupby(StateModel().fit(weekly).predict(weekly)).mean()
    assert clicks["active"] > clicks["observer"] > clicks["disengaged"]


def test_oulad_loader(tmp_path):
    keys = {"code_module": "FFF", "code_presentation": "2014J"}
    other = {"code_module": "AAA", "code_presentation": "2014J"}
    tables = {
        "studentInfo": [{**keys, "id_student": i, "final_result": r} for i, r in [(1, "Pass"), (2, "Withdrawn"), (3, "Withdrawn")]],
        "studentRegistration": [{**keys, "id_student": i, "date_unregistration": d} for i, d in [(1, None), (2, 10), (3, -5)]],
        "courses": [{**keys, "module_presentation_length": 21}],
        "vle": [{**keys, "id_site": 7, "activity_type": "forumng"}, {**keys, "id_site": 8, "activity_type": "quiz"}],
        "studentVle": [{**keys, "id_student": 1, "id_site": 7, "date": 0, "sum_click": 4},
                       {**keys, "id_student": 1, "id_site": 8, "date": 8, "sum_click": 2},
                       {**other, "id_student": 1, "id_site": 7, "date": 0, "sum_click": 50}],
    }
    for name, rows in tables.items():
        pd.DataFrame(rows).to_csv(tmp_path / f"{name}.csv", index=False)
    course = load_oulad(tmp_path)
    assert course.learners.index.tolist() == [1, 2] and course.n_weeks == 3
    weekly = weekly_features(course)
    assert weekly.loc[(1, 1), "forum_clicks"] == 4 and weekly.loc[(1, 2), "quiz_clicks"] == 2
    with pytest.raises(ValueError):
        load_oulad(tmp_path, module="ZZZ")


def test_full_run_writes_results(tmp_path):
    run(simulate_course(n_learners=150, seed=4), tmp_path)
    assert {p.name for p in tmp_path.iterdir()} == {"results.md", "weekly_states.png", "survival.png", "importance.png"}
