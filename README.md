# Kirana10 analytics: Hack4Hack Analytics Challenge 2026, Round 1

Team Dan Lab (team code 42A702). This repo reproduces every number in the Round 1 answer sheet
and the board report from the six raw CSVs.

## Run it

```
python3 analysis.py --data Kirana10_Round1_Dataset
python3 charts.py
```

`analysis.py` prints the answer sheet and writes `answers.json` plus the tables in `tables/`.
`charts.py` writes the report figures to `figs/`. Requirements: Python 3, pandas, numpy,
matplotlib. Put the unzipped dataset in `Kirana10_Round1_Dataset/`.

## Cleaning decisions

1. Exact duplicate rows dropped (2,886 rows from the ingestion retry).
2. QA test accounts dropped (2,550 rows) and store S000 dropped (its 1,787 rows are all QA).
3. **Pune POS unit break:** stores P01, P02 and P03 moved to a new POS on 2026-09-15 and from
   that timestamp write gmv, discount and delivery_fee in paise. All three break on the same day
   (median gmv Rs 384 on 14 Sep, Rs 41,914 on 15 Sep; gmv per item goes from Rs 89 to Rs 8,800).
   Those three stores are divided by 100 from that date. Uncorrected, November GMV reads
   Rs 39.94 crore instead of Rs 3.53 crore.
4. All `_utc` columns converted to Asia/Kolkata before any month or week cut; weeks start Monday.
5. Cost model applied exactly as the brief defines it.

## Answers

| Q | Answer |
|---|---|
| A1 | 473,660 clean delivered orders |
| A2 | Rs 2,44,41,776.73 October net revenue |
| A3 | CM per order Sep +18.13, Nov -69.92 |
| A4 | July cohort 7,297, 30-day repeat 71.50% |
| A5 | Late first order 59.18%, on-time 72.87% |
| A6 | B03, week of 2026-09-07 |
| A7 | RD1598, RD8567, RD9255, RD6214; 126 accounts; Rs 20,64,098 |
| A8 | v4.9 10.227%, v5.0 7.731%, within-city +0.736 pp, better |
| A9 | 67.31%, Rs 432.09, Rs 388.13 |
| A10 | google 224.82, meta 181.06, referral 115.74, influencer 3,711.42; cheapest referral, dearest influencer |

## Notes

The dataset is fictional and was generated for the challenge; it is not included here.
