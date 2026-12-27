# Results: simulated course

- Learners: 400, weeks: 12
- Learners who disengaged (two weeks in a row): 31.5%
- Agreement with hierarchical clustering (adjusted Rand index): 0.61
- Log-rank test, forum use in week 1: p = 0.26
- Warning test: 220 learner-weeks after week 6, 16.8% followed by disengagement within two weeks

## Engagement states (average week in each state)

| state | clicks | active_days | forum_clicks | quiz_clicks | resources_viewed | share_of_weeks |
| --- | --- | --- | --- | --- | --- | --- |
| active | 179.29 | 5.75 | 5.37 | 6.61 | 14.09 | 0.449 |
| disengaged | 1.97 | 0.34 | 0.01 | 0.0 | 0.39 | 0.152 |
| observer | 51.09 | 3.12 | 0.34 | 1.16 | 5.92 | 0.399 |

## Choosing the number of clusters

| clusters | inertia | silhouette |
| --- | --- | --- |
| 2 | 10982.807 | 0.46 |
| 3 | 6571.17 | 0.456 |
| 4 | 4777.291 | 0.452 |
| 5 | 3397.289 | 0.493 |
| 6 | 2505.67 | 0.511 |

## Early disengagement and final outcome

| group | learners | poor_outcome_rate |
| --- | --- | --- |
| disengaged early | 32 | 0.375 |
| not disengaged early | 362 | 0.213 |

## Week 1 signs of later disengagement (Cox model)

| covariate | hazard_ratio | lower_95 | upper_95 | p |
| --- | --- | --- | --- | --- |
| active_days | 0.801 | 0.643 | 0.997 | 0.047 |
| forum_clicks | 1.065 | 0.847 | 1.339 | 0.588 |
| quiz_clicks | 1.109 | 0.902 | 1.363 | 0.325 |

## Early warning on unseen learners in later weeks

| model | recall | precision | average_precision | roc_auc | share_flagged |
| --- | --- | --- | --- | --- | --- |
| Random Forest | 0.243 | 0.321 | 0.281 | 0.731 | 0.127 |
| Decision tree | 0.432 | 0.205 | 0.195 | 0.575 | 0.355 |
| Logistic Regression | 0.703 | 0.277 | 0.267 | 0.71 | 0.427 |
| Rule: clicks halved | 0.216 | 0.333 | 0.204 | 0.564 | 0.109 |

## Highest-risk examples

| learner | week | risk | reason | disengaged_in_next_2_weeks |
| --- | --- | --- | --- | --- |
| 21 | 8 | 0.84 | low clicks so far and few clicks this week | False |
| 219 | 7 | 0.74 | low clicks so far and few clicks this week | False |
| 393 | 9 | 0.74 | low clicks so far and few clicks this week | False |
| 165 | 8 | 0.73 | low clicks so far and few clicks this week | False |
| 245 | 8 | 0.72 | low clicks so far and few clicks this week | True |
| 113 | 9 | 0.68 | low clicks so far and few clicks this week | False |
| 363 | 8 | 0.64 | low clicks so far and few resources opened so far | False |
| 276 | 7 | 0.62 | low clicks so far and few resources opened so far | False |
| 307 | 9 | 0.59 | few clicks this week and few resources opened this week | True |
| 151 | 7 | 0.59 | low clicks so far and few clicks this week | True |
