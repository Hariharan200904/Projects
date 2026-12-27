# Why does the same flight cost different amounts?

A literature review of the factors and algorithms behind online airfare variation, by Hariharan Murugan. Written for DTI 7101 (Research Workshop in Digital Transformation and Innovation), October 2026.

**[Read the review](report/Literature_Review.docx)**

## Questions

1. What factors cause airline ticket prices to change when booking online?
2. How do pricing algorithms and AI-based systems affect these price changes?

## What the review found

Across 20 peer-reviewed sources published between 1993 and 2021:

- **Airlines segment travellers.** Fares change with booking time, day of purchase, remaining seats and willingness to pay. Competition limits how far airlines can take this.
- **Algorithms carry out the strategy.** They turn demand and seat forecasts into fares. Consumer prediction tools can push fares down too.
- **Many contradictions come from the data.** Studies of advertised fares and studies of fares actually paid reach different answers, for example on weekend prices.
- **Personalised pricing is mostly untested.** The one study that tested for it found no evidence, using three airlines over a short period.

![Which sources cover which subtheme](figures/synthesis_matrix.png)

The number in brackets is how many of the 20 sources cover each subtheme.

## Data

- [`data/synthesis_matrix.csv`](data/synthesis_matrix.csv): each source, the type of price data it uses, the subthemes it covers (1 = yes) and its DOI where the review lists one.
- [`data/contested_questions.csv`](data/contested_questions.csv): six questions where studies disagree, and what explains the difference.

Both tables come from the review (Appendix A and Table 1).

To redraw the figure:

```bash
pip install -r requirements.txt
python summarise_matrix.py
```

## Limits

One person did the screening, and only English-language sources from three search platforms were used. Most of the evidence predates 2015, and none covers airline pricing after the pandemic.
