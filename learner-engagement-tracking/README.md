# Tracking learner engagement in e-learning over time

Online teachers often notice that a student has stopped taking part only after they fail or leave. This project follows engagement **week by week**, using only the click logs a course platform already collects. No cameras or personal background data are used.

It contains:

- **The report** (not included in this repository): a survey of 13 recent papers and a proposed four-step framework, by Hariharan Murugan and Aditya Potharala (University of Ottawa, 2026).
- **The code**: an implementation of that framework, tested on two real courses.

> The report is a survey and design study and ran no experiments. The code and the results below were added after it was finished.

## How it works

| Step | Method | Output |
| --- | --- | --- |
| 1. Weekly features | Count clicks, active days, forum and quiz clicks, resources opened | One row per learner per week |
| 2. Engagement states | PCA and K-Means | Active, observer or disengaged, for every week |
| 3. Survival analysis | Kaplan-Meier and Cox | When learners first disengage, and the early signs |
| 4. Early warning | Random Forest | Who may disengage in the next two weeks, with a reason |

"Disengaged" means two weeks in a row in the disengaged state.

![Weekly states of 40 learners](results/oulad_FFF_2014J/weekly_states.png)

## Results on real data

Tested on two courses from the [Open University Learning Analytics Dataset](https://analyse.kmi.open.ac.uk/open-dataset) (OULAD).

**Early disengagement goes with poor outcomes.** Among learners still registered halfway through the course, those who had already disengaged failed or withdrew far more often.

| Course | Disengaged early | Not disengaged early |
| --- | --- | --- |
| FFF 2014J | 47.8% | 8.9% |
| BBB 2014J | 36.0% | 9.0% |

**Week 1 forum use goes with staying engaged longer.** This is a link, not proof that the forum is the cause.

![Time to first disengagement](results/oulad_FFF_2014J/survival.png)

**The two-week warning is weak so far.** It was tested on learners and weeks the models had not seen.

| Course | Model | Recall | Precision | ROC AUC |
| --- | --- | --- | --- | --- |
| FFF 2014J | Random Forest | 0.12 | 0.19 | 0.64 |
| FFF 2014J | Decision tree | 0.61 | 0.14 | 0.61 |
| FFF 2014J | Logistic Regression | 0.46 | 0.16 | 0.62 |
| FFF 2014J | Rule: clicks halved | 0.28 | 0.13 | 0.52 |
| BBB 2014J | Random Forest | 0.25 | 0.20 | 0.69 |
| BBB 2014J | Decision tree | 0.34 | 0.14 | 0.66 |
| BBB 2014J | Logistic Regression | 0.53 | 0.17 | 0.68 |
| BBB 2014J | Rule: clicks halved | 0.19 | 0.08 | 0.47 |

The Random Forest does not clearly beat Logistic Regression, and most warnings are false alarms. It is not ready for use with students.

Full tables: [FFF 2014J](results/oulad_FFF_2014J/results.md), [BBB 2014J](results/oulad_BBB_2014J/results.md), [simulated course](results/simulated/results.md).

## Run it

Needs Python 3.11 or newer.

```bash
pip install -r requirements.txt
python run.py
```

This uses a small simulated course, so nothing has to be downloaded. The simulated data is invented and only shows that the code works.

To use the real data:

```bash
pip install -r requirements-dev.txt
python scripts/download_oulad.py
python run.py --oulad data/oulad --module FFF --presentation 2014J
```

To run the tests: `python -m pytest`

## Limits

- Clicks measure behaviour only. A student who studies offline looks disengaged.
- The states come from clustering, so there is no true label to compare them with.
- More than 90% of learners in both courses have at least one two-week quiet period, partly because activity stops near the end of the course. The definition of disengagement may be too broad for long courses.
- OULAD counts clicks, not messages or attempts, so forum and quiz activity are measured in clicks. The report describes posts and quiz attempts.
- Both courses come from one university.
- Warnings should lead to support, never to a penalty.

## Files

```
engagement/   the four steps, the OULAD loader and the simulated course
results/      tables and figures from each run
scripts/      OULAD download
tests/        automated tests
run.py        start here
```

## Data credit

J. Kuzilek, M. Hlosta and Z. Zdrahal, "Open University Learning Analytics dataset," *Scientific Data*, vol. 4, 170171, 2017, [doi:10.1038/sdata.2017.171](https://doi.org/10.1038/sdata.2017.171). Licensed CC BY 4.0. The data itself is not stored in this repository.
