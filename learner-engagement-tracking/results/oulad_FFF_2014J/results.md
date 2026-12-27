# Results: OULAD FFF 2014J

- Learners: 2169, weeks: 38
- Learners who disengaged (two weeks in a row): 92.3%
- Agreement with hierarchical clustering (adjusted Rand index): 0.81
- Log-rank test, forum use in week 1: p = 2.4e-34
- Warning test: 2417 learner-weeks after week 19, 11.3% followed by disengagement within two weeks

## Engagement states (average week in each state)

| state | clicks | active_days | forum_clicks | quiz_clicks | resources_viewed | share_of_weeks |
| --- | --- | --- | --- | --- | --- | --- |
| active | 235.63 | 4.42 | 22.28 | 92.69 | 19.43 | 0.15 |
| disengaged | 0.71 | 0.19 | 0.03 | 0.01 | 0.33 | 0.525 |
| observer | 79.36 | 3.51 | 14.16 | 0.27 | 11.67 | 0.325 |

## Choosing the number of clusters

| clusters | inertia | silhouette |
| --- | --- | --- |
| 2 | 114358.742 | 0.658 |
| 3 | 54157.426 | 0.694 |
| 4 | 32201.445 | 0.692 |
| 5 | 24926.871 | 0.676 |
| 6 | 18799.051 | 0.68 |

## Early disengagement and final outcome

| group | learners | poor_outcome_rate |
| --- | --- | --- |
| disengaged early | 962 | 0.478 |
| not disengaged early | 675 | 0.089 |

## Week 1 signs of later disengagement (Cox model)

| covariate | hazard_ratio | lower_95 | upper_95 | p |
| --- | --- | --- | --- | --- |
| active_days | 0.807 | 0.754 | 0.864 | <0.001 |
| forum_clicks | 0.762 | 0.709 | 0.818 | <0.001 |
| quiz_clicks | 0.955 | 0.905 | 1.007 | 0.090 |

## Early warning on unseen learners in later weeks

| model | recall | precision | average_precision | roc_auc | share_flagged |
| --- | --- | --- | --- | --- | --- |
| Random Forest | 0.125 | 0.191 | 0.166 | 0.637 | 0.074 |
| Decision tree | 0.61 | 0.145 | 0.15 | 0.608 | 0.474 |
| Logistic Regression | 0.463 | 0.157 | 0.176 | 0.624 | 0.333 |
| Rule: clicks halved | 0.283 | 0.126 | 0.116 | 0.517 | 0.253 |

## Highest-risk examples

| learner | week | risk | reason | disengaged_in_next_2_weeks |
| --- | --- | --- | --- | --- |
| 652087 | 23 | 0.83 | few active days per week so far and few resources opened so far | False |
| 615356 | 26 | 0.81 | few active days per week so far and few active days this week | True |
| 441165 | 28 | 0.8 | few active days per week so far and few resources opened so far | False |
| 656323 | 22 | 0.77 | few active days per week so far and few resources opened so far | False |
| 628888 | 26 | 0.77 | few active days per week so far and few active days this week | False |
| 2599883 | 28 | 0.74 | few active days per week so far and few active days this week | False |
| 632074 | 21 | 0.73 | few active days per week so far and few resources opened so far | False |
| 572213 | 23 | 0.72 | few active days per week so far and few resources opened so far | True |
| 689347 | 28 | 0.72 | few active days per week so far and few resources opened so far | False |
| 645003 | 23 | 0.72 | few resources opened so far and few active days per week so far | True |
