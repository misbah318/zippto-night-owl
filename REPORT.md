# Zippto Night Owl: report

Setup for queries: `o` = cleaned delivered orders, `s = o[o.ts >= "2026-09-28"]`. Full code: `analysis.py`.

## Answer table

| Question | Answer | Query |
|---|---|---|
| Q1 delivered orders | 316981 | `len(o)` |
| Q2 city ranking | Bengaluru 32,123,772, Mumbai 29,164,027, Gurugram 17,017,373, Hyderabad 16,815,853 | `s.groupby('city')[['gmv','refund']].sum(); gmv - refund, sorted` |
| Q3 night share % | 16.89 | `100*s.night.mean()` |
| Q4 AOV night / day | 475.08 / 575.30 | `s.groupby('night').gmv.mean()` |
| Q5 on-time % night / day | 80.31 / 66.58 | `(s.delivered_minutes<=s.promised_minutes).groupby(s.night).mean()` |
| Q6 CM per order night / day | -21.52 / 97.17 | `(0.22*(gmv-discount)+delivery_fee - rider - 7 - store_cost).groupby(night).mean()` |
| Q7 worst city | Hyderabad (-52.14) | `s[s.night].groupby('city').margin.mean().sort_values()` |
| Q8 night repeat % | 85.72 | `n=s[s.night].groupby('customer_id').size(); (n>=2).mean()` |
| Q9 refund rate % night / day | 2.72 / 1.81 | `100*s.groupby('night').refund.sum()/s.groupby('night').gmv.sum()` |
| Q10 duplicates removed | 3702 | `o.order_id.duplicated().sum()` |
| Q11 raw UTC rows | 102224 | `o.created_at.str.endswith('Z').sum()` |
| Q12 night orders/user free, control, lift | 0.7467, 0.6501, 14.85% | `night orders per group / assigned users in group` |

## Data quality

| issue | rows_affected | fix | rows_before | rows_after |
|---|---|---|---|---|
| UTC timestamps mixed with IST | 102224 | add 5h30m | 340249 | 340249 |
| City spellings | 102359 | map to 4 names | 340249 | 340249 |
| Duplicate rows | 3702 | keep one row per order_id | 340249 | 336547 |
| Test orders | 900 | drop is_test | 336547 | 335647 |
| Refunds stored as negative rows | 10005 | move to a refund column on the original order | 335647 | 325642 |
| Cancelled orders | 8661 | keep delivered only | 325642 | 316981 |

## Unit economics by city and hour band (since launch)

| city | hour_band | revenue | rider_cost | packaging | store_cost | margin |
|---|---|---|---|---|---|---|
| Bengaluru | 00-04 night | 114.393 | 58.0 | 7.0 | 51.162 | -1.769 |
| Bengaluru | 04-10 | 139.008 | 34.0 | 7.0 | 0.0 | 98.008 |
| Bengaluru | 10-16 | 139.857 | 34.0 | 7.0 | 0.0 | 98.857 |
| Bengaluru | 16-20 | 137.968 | 34.0 | 7.0 | 0.0 | 96.968 |
| Bengaluru | 20-24 | 138.41 | 36.968 | 7.0 | 0.0 | 94.442 |
| Gurugram | 00-04 night | 112.685 | 58.0 | 7.0 | 98.339 | -50.655 |
| Gurugram | 04-10 | 138.751 | 34.0 | 7.0 | 0.0 | 97.751 |
| Gurugram | 10-16 | 139.788 | 34.0 | 7.0 | 0.0 | 98.788 |
| Gurugram | 16-20 | 139.29 | 34.0 | 7.0 | 0.0 | 98.29 |
| Gurugram | 20-24 | 139.434 | 37.0 | 7.0 | 0.0 | 95.434 |
| Hyderabad | 00-04 night | 114.655 | 58.0 | 7.0 | 101.798 | -52.143 |
| Hyderabad | 04-10 | 138.375 | 34.0 | 7.0 | 0.0 | 97.375 |
| Hyderabad | 10-16 | 138.526 | 34.0 | 7.0 | 0.0 | 97.526 |
| Hyderabad | 16-20 | 138.891 | 34.0 | 7.0 | 0.0 | 97.891 |
| Hyderabad | 20-24 | 139.698 | 36.975 | 7.0 | 0.0 | 95.723 |
| Mumbai | 00-04 night | 113.008 | 58.0 | 7.0 | 57.417 | -9.408 |
| Mumbai | 04-10 | 138.365 | 34.0 | 7.0 | 0.0 | 97.365 |
| Mumbai | 10-16 | 139.288 | 34.0 | 7.0 | 0.0 | 98.288 |
| Mumbai | 16-20 | 138.323 | 34.0 | 7.0 | 0.0 | 97.323 |
| Mumbai | 20-24 | 139.498 | 36.977 | 7.0 | 0.0 | 95.521 |

## Experiment

| Unnamed: 0 | free | control | diff | ci_low | ci_high | lift_pct | p_value |
|---|---|---|---|---|---|---|---|
| balance: pre_orders | 3.408 | 3.414 | -0.007 | -0.065 | 0.052 | -0.192 | 0.826 |
| balance: pre_gmv | 1961.779 | 1972.911 | -11.131 | -46.188 | 23.926 | -0.564 | 0.534 |
| conversion | 0.215 | 0.212 | 0.004 | -0.004 | 0.011 | 1.668 | 0.377 |
| night orders per user | 0.747 | 0.65 | 0.097 | 0.067 | 0.126 | 14.855 | 0.0 |
| night var. CM per user | 27.821 | 40.298 | -12.477 | -14.155 | -10.799 | -30.962 | 0.0 |
| all-day var. CM per user | 364.371 | 371.836 | -7.465 | -13.772 | -1.158 | -2.008 | 0.02 |
| night AOV (converters) | 473.893 | 474.338 | -0.445 | -6.447 | 5.557 | -0.094 | 0.884 |
| night CM per order (converters) | 36.888 | 61.933 | -25.045 | -26.362 | -23.727 | -40.438 | 0.0 |

## Experiment by week (novelty check)

| week | control | free_delivery | free_per_user | control_per_user | lift_pct | days |
|---|---|---|---|---|---|---|
| 2026-09-28 | 1659 | 2287 | 0.108 | 0.079 | 36.573 | 7 |
| 2026-10-05 | 1649 | 2117 | 0.1 | 0.079 | 27.188 | 7 |
| 2026-10-12 | 1779 | 2012 | 0.095 | 0.085 | 12.047 | 7 |
| 2026-10-19 | 1652 | 1908 | 0.09 | 0.079 | 14.423 | 7 |
| 2026-10-26 | 1675 | 1863 | 0.088 | 0.08 | 10.191 | 7 |
| 2026-11-02 | 1703 | 1934 | 0.092 | 0.081 | 12.509 | 7 |
| 2026-11-09 | 1711 | 1856 | 0.088 | 0.082 | 7.467 | 7 |
| 2026-11-16 | 1761 | 1777 | 0.084 | 0.084 | -0.029 | 7 |

## Bonus: day orders per week

| night_user | pre_per_week | post_per_week |
|---|---|---|
| False | 0.425 | 0.43 |
| True | 0.432 | 0.43 |

## Bonus: 4-week night forecast

| week_ahead | night_orders |
|---|---|
| 1.0 | 3570.0 |
| 2.0 | 3570.0 |
| 3.0 | 3570.0 |
| 4.0 | 3570.0 |

## Method and caveats
- Margin = 22% of (GMV − discount) + delivery fee − rider − packaging − night store cost. Store cost: 16 night stores × 56 nights × ₹2,300, including empty store-nights.
- All experiment margins exclude fixed night store cost.
- Refunds are not deducted from margin (the cost sheet's definition). Reversing their 22% margin gives −₹24.36 night and ₹94.88 day.
- Randomisation: 21,098 vs 20,902 users (SRM p=0.34), city mix p=0.49, pre-launch orders and GMV balanced.
- Tests are Welch t-tests with 95% normal CIs, one row per assigned user (AOV and margin per order: per converting user, so they describe self-selected users).
- No correction for multiple tests. The novelty pattern is a visible weekly trend, not a formal test.
- Forecast: average by weekday over the last 28 days; 28-day holdout MAPE 5.6%. It ignores trend and policy changes.

## AI judgment
- **Where AI helped:** Claude wrote the cleaning, analysis, dashboard and drafts.
- **How it was checked:** duplicate copies were compared field by field (none disagree), every refund matches a delivered order, and row counts are logged at each step.
- **A wrong turn:** the first profiling check counted fully identical rows and found 1,133 duplicates. That misses copies of one order saved once in IST and once in UTC. De-duplicating on `order_id` finds 3,702.
