import pandas as pd
a = pd.read_csv('results/answers.csv', index_col=0).answer
Q = ["len(o)",
 "s.groupby('city')[['gmv','refund']].sum(); gmv - refund, sorted",
 "100*s.night.mean()", "s.groupby('night').gmv.mean()",
 "(s.delivered_minutes<=s.promised_minutes).groupby(s.night).mean()",
 "(0.22*(gmv-discount)+delivery_fee - rider - 7 - store_cost).groupby(night).mean()",
 "s[s.night].groupby('city').margin.mean().sort_values()",
 "n=s[s.night].groupby('customer_id').size(); (n>=2).mean()",
 "100*s.groupby('night').refund.sum()/s.groupby('night').gmv.sum()",
 "o.order_id.duplicated().sum()", "o.created_at.str.endswith('Z').sum()",
 "night orders per group / assigned users in group"]
def md(name): 
    t = pd.read_csv(f'results/{name}.csv').round(3)
    return '\n'.join(['| '+' | '.join(t.columns)+' |', '|'+'---|'*len(t.columns)] + ['| '+' | '.join(map(str,r))+' |' for r in t.values])
out = ['# Zippto Night Owl: report', 'Setup for queries: `o` = cleaned delivered orders, `s = o[o.ts >= "2026-09-28"]`. Full code: `analysis.py`.',
 '## Answer table', '| Question | Answer | Query |', '|---|---|---|'] 
table = '\n'.join(f'| {k} | {v} | `{q}` |' for (k,v),q in zip(a.items(),Q))
out = '\n\n'.join(out[:3]) + '\n\n' + '\n'.join(out[3:]) + '\n' + table
for title,name in [('Data quality','data_quality'),('Unit economics by city and hour band (since launch)','unit_economics_city_band'),('Experiment','experiment'),('Experiment by week (novelty check)','experiment_weekly'),('Bonus: day orders per week','bonus_day_orders'),('Bonus: 4-week night forecast','bonus_forecast')]:
    out += f'\n\n## {title}\n\n{md(name)}'
out += '''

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
'''
open('REPORT.md','w').write(out)
