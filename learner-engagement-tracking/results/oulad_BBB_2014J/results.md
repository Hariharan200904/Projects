# Results: OULAD BBB 2014J

- Learners: 2052, weeks: 37
- Learners who disengaged (two weeks in a row): 96.8%
- Agreement with hierarchical clustering (adjusted Rand index): 0.78
- Log-rank test, forum use in week 1: p = 1.6e-43
- Warning test: 908 learner-weeks after week 18, 10.0% followed by disengagement within two weeks

## Engagement states (average week in each state)

| state | clicks | active_days | forum_clicks | quiz_clicks | resources_viewed | share_of_weeks |
| --- | --- | --- | --- | --- | --- | --- |
| active | 113.2 | 2.81 | 6.86 | 41.16 | 9.71 | 0.053 |
| disengaged | 0.18 | 0.11 | 0.0 | 0.0 | 0.12 | 0.604 |
| observer | 42.91 | 2.42 | 5.51 | 0.06 | 6.8 | 0.343 |

## Choosing the number of clusters

| clusters | inertia | silhouette |
| --- | --- | --- |
| 2 | 157665.393 | 0.658 |
| 3 | 90403.878 | 0.709 |
| 4 | 46005.615 | 0.751 |
| 5 | 34300.319 | 0.757 |
| 6 | 26513.136 | 0.758 |

## Early disengagement and final outcome

| group | learners | poor_outcome_rate |
| --- | --- | --- |
| disengaged early | 1373 | 0.36 |
| not disengaged early | 300 | 0.09 |

## Week 1 signs of later disengagement (Cox model)

| covariate | hazard_ratio | lower_95 | upper_95 | p |
| --- | --- | --- | --- | --- |
| active_days | 0.801 | 0.758 | 0.847 | <0.001 |
| forum_clicks | 0.744 | 0.7 | 0.79 | <0.001 |

## Early warning on unseen learners in later weeks

| model | recall | precision | average_precision | roc_auc | share_flagged |
| --- | --- | --- | --- | --- | --- |
| Random Forest | 0.253 | 0.204 | 0.177 | 0.69 | 0.124 |
| Decision tree | 0.341 | 0.137 | 0.143 | 0.657 | 0.25 |
| Logistic Regression | 0.527 | 0.167 | 0.184 | 0.678 | 0.317 |
| Rule: clicks halved | 0.187 | 0.076 | 0.096 | 0.467 | 0.246 |

## Highest-risk examples

| learner | week | risk | reason | disengaged_in_next_2_weeks |
| --- | --- | --- | --- | --- |
| 618197 | 20 | 0.74 | few active days per week so far and few resources opened so far | False |
| 404415 | 23 | 0.71 | few resources opened so far and few active days per week so far | False |
| 1533277 | 29 | 0.69 | few resources opened so far and few active days per week so far | True |
| 694338 | 20 | 0.68 | few active days per week so far and few resources opened so far | False |
| 561618 | 19 | 0.67 | few resources opened so far and few active days per week so far | False |
| 676428 | 20 | 0.66 | few active days per week so far and few resources opened so far | False |
| 226839 | 32 | 0.65 | few resources opened so far and few active days per week so far | False |
| 689406 | 21 | 0.65 | few resources opened so far and few active days per week so far | True |
| 582898 | 32 | 0.61 | few resources opened so far and few resources opened this week | False |
| 467396 | 31 | 0.61 | few resources opened so far and few resources opened this week | False |
