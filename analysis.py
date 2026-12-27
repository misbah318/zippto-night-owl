"""Clean the data, answer the 12 questions, run unit economics, experiment and bonus."""
import json, numpy as np, pandas as pd
from scipy import stats
LAUNCH = pd.Timestamp('2026-09-28')
CITY = {'bombay':'Mumbai','mumbai':'Mumbai','bengaluru':'Bengaluru','bangalore':'Bengaluru','blr':'Bengaluru',
        'gurugram':'Gurugram','gurgaon':'Gurugram','hyderabad':'Hyderabad','hyd':'Hyderabad'}
cost = json.load(open('data/cost_sheet.json'))
rider = pd.read_csv('data/cost_rider_by_hour.csv').set_index('hour').rider_cost_per_order
stores = pd.read_csv('data/stores.csv')
def save(df, name): df.to_csv(f'results/{name}.csv'); print(f'\n## {name}\n{df.round(3).to_string()}')

# ---------- cleaning ----------
o = pd.read_csv('data/orders.csv'); log = []
def step(issue, affected, fix, before): log.append((issue, affected, fix, before, len(o)))
utc = o.created_at.str.endswith('Z')
t = pd.to_datetime(o.created_at.str.replace('T',' ').str.rstrip('Z'))
o['ts'] = t + pd.to_timedelta(np.where(utc, 330, 0), unit='m')
step('UTC timestamps mixed with IST', int(utc.sum()), 'add 5h30m', len(o))
bad = int((~o.city.isin(CITY.values())).sum())
o['city'] = o.city.str.strip().str.lower().map(CITY); assert o.city.notna().all()
step('City spellings', bad, 'map to 4 names', len(o))
n = len(o); d = int(o.order_id.duplicated().sum())
clash = o.groupby('order_id')[['customer_id','store_id','ts','gmv','status']].nunique().gt(1).sum()
print('duplicate copies that disagree:', clash.to_dict())
o = o.drop_duplicates('order_id'); step('Duplicate rows', d, 'keep one row per order_id', n)
n = len(o); o = o[~o.is_test]; step('Test orders', n-len(o), 'drop is_test', n)
ref = o[o.status=='REFUNDED'].copy(); ref['oid'] = ref.order_id.str.removesuffix('-R')
n = len(o); o = o[o.status!='REFUNDED']; step('Refunds stored as negative rows', len(ref), 'move to a refund column on the original order', n)
n = len(o); o = o[o.status=='DELIVERED'].copy(); step('Cancelled orders', n-len(o), 'keep delivered only', n)
r = -ref.groupby('oid').gmv.sum(); print('refunds without a delivered order:', int((~r.index.isin(o.order_id)).sum()))
o['refund'] = o.order_id.map(r).fillna(0)
save(pd.DataFrame(log, columns=['issue','rows_affected','fix','rows_before','rows_after']).set_index('issue'), 'data_quality')

# ---------- derived columns ----------
o['hour'] = o.ts.dt.hour; o['night'] = o.hour < 4; o['since'] = o.ts >= LAUNCH
o['week'] = (o.ts.dt.normalize() - pd.to_timedelta(o.ts.dt.dayofweek, unit='D')).dt.date
o['hour_band'] = pd.cut(o.hour, [-1,3,9,15,19,23], labels=['00-04 night','04-10','10-16','16-20','20-24']).astype(str)
o['revenue'] = cost['gross_margin_on_goods']*(o.gmv-o.discount) + o.delivery_fee
o['rider_cost'] = o.hour.map(rider); o['packaging'] = cost['packaging_cost_per_order']
o['on_time'] = o.delivered_minutes <= o.promised_minutes
nights = (o.ts.max().normalize()-LAUNCH).days + 1
ns = stores[stores.night_enabled]
print('date range', o.ts.min(), o.ts.max(), 'nights', nights, 'night stores', len(ns), 'of', len(stores))
print('night orders before launch', int((o.night & ~o.since).sum()), '| night orders at non-night stores', int((o.night & o.since & ~o.store_id.isin(ns.store_id)).sum()))
store_cost = cost['night_store_cost_per_store_per_night_inr']
days = pd.Series(pd.date_range(LAUNCH, periods=nights))
wk = (days - pd.to_timedelta(days.dt.dayofweek, unit='D')).dt.date.value_counts()
# store cost: Rs 2300 per store-night, spread over that store-night's night orders
mask = o.night & o.since
day_key = o.ts.dt.normalize()
size = o[mask].groupby([o.store_id[mask], day_key[mask]]).size()
empty = len(ns)*nights - len(size)
print('empty store-nights', empty)
o['store_cost'] = 0.0
o.loc[mask,'store_cost'] = store_cost / o[mask].groupby([o.store_id[mask], day_key[mask]]).order_id.transform('size')
if empty:  # cost of store-nights with no orders is spread over the same store's night orders
    idle = (nights - size.groupby(level=0).size()) * store_cost
    n_orders = o[mask].groupby('store_id').size()
    o.loc[mask,'store_cost'] += o.loc[mask,'store_id'].map(idle / n_orders)
assert abs(o.store_cost.sum() - len(ns)*nights*store_cost) < 1
o['margin'] = o.revenue - o.rider_cost - o.packaging - o.store_cost
ex = pd.read_csv('data/experiment_assignment.csv')
o = o.merge(ex[['customer_id','experiment_group']], on='customer_id', how='left')

# ---------- 12 questions ----------
s = o[o.since].copy(); s['period'] = np.where(s.night,'night','day')
g = s.groupby('period')
city = s.groupby('city')[['gmv','refund']].sum(); city['net_gmv'] = city.gmv-city.refund
save(city.sort_values('net_gmv', ascending=False), 'q2_city_net_gmv')
e = g.agg(orders=('order_id','size'), gmv=('gmv','sum'), aov=('gmv','mean'), on_time_pct=('on_time','mean'), revenue=('revenue','mean'),
          rider=('rider_cost','mean'), packaging=('packaging','mean'), store=('store_cost','mean'), cm_per_order=('margin','mean'), refund=('refund','sum'))
e['on_time_pct'] *= 100; e['refund_rate_pct'] = 100*e.refund/e.gmv
e['cm_if_refunds_reverse_margin'] = e.cm_per_order - cost['gross_margin_on_goods']*e.refund/e.orders
save(e.T, 'q3_to_q9_night_vs_day')
nc = s[s.night].groupby('city').margin.mean().sort_values(); save(nc.to_frame(), 'q7_night_cm_by_city')
per = s[s.night].groupby('customer_id').size()
answers = {'Q1 delivered orders': len(o), 'Q2 city ranking': ', '.join(f'{c} {v:,.0f}' for c,v in city.net_gmv.sort_values(ascending=False).items()),
 'Q3 night share %': round(100*s.night.mean(),2), 'Q4 AOV night / day': f"{e.aov.night:.2f} / {e.aov.day:.2f}",
 'Q5 on-time % night / day': f"{e.on_time_pct.night:.2f} / {e.on_time_pct.day:.2f}",
 'Q6 CM per order night / day': f"{e.cm_per_order.night:.2f} / {e.cm_per_order.day:.2f}",
 'Q7 worst city': f'{nc.index[0]} ({nc.iloc[0]:.2f})', 'Q8 night repeat %': round(100*(per>=2).mean(),2),
 'Q9 refund rate % night / day': f"{e.refund_rate_pct.night:.2f} / {e.refund_rate_pct.day:.2f}",
 'Q10 duplicates removed': d, 'Q11 raw UTC rows': int(utc.sum())}

# ---------- unit economics ----------
ue = s.groupby(['city','hour_band'])[['revenue','rider_cost','packaging','store_cost','margin']].mean()
save(ue, 'unit_economics_city_band')

# ---------- experiment ----------
u = ex.set_index('customer_id'); cu = pd.read_csv('data/customers.csv').set_index('customer_id'); u = u.join(cu)
pre = o[~o.since].groupby('customer_id').agg(pre_orders=('gmv','size'), pre_gmv=('gmv','sum'))
ns_ = s[s.night].assign(var_cm=lambda x: x.revenue-x.rider_cost-x.packaging)
post = ns_.groupby('customer_id').agg(night_orders=('gmv','size'), night_gmv=('gmv','sum'), night_var_cm=('var_cm','sum'))
u = u.join(pre).join(post).fillna({k:0 for k in ['pre_orders','pre_gmv','night_orders','night_gmv','night_var_cm']})
u['converted'] = (u.night_orders>0).astype(float)
dayu = s[~s.night].assign(cm=lambda x: x.revenue-x.rider_cost-x.packaging).groupby('customer_id').cm.sum()
u['total_var_cm'] = u.night_var_cm + dayu.reindex(u.index).fillna(0)
fd, ct = u[u.experiment_group=='free_delivery'], u[u.experiment_group=='control']
counts = [len(fd), len(ct)]
print('\ngroups', counts, 'SRM p =', stats.chisquare(counts).pvalue)
print('city balance p =', stats.chi2_contingency(pd.crosstab(u.city,u.experiment_group)).pvalue)
def compare(a, b):
    diff = a.mean()-b.mean(); se = np.sqrt(a.var()/len(a)+b.var()/len(b))
    return dict(free=a.mean(), control=b.mean(), diff=diff, ci_low=diff-1.96*se, ci_high=diff+1.96*se,
                lift_pct=100*diff/b.mean(), p_value=stats.ttest_ind(a,b,equal_var=False).pvalue)
rows = {f'balance: {m}': compare(fd[m], ct[m]) for m in ['pre_orders','pre_gmv']}
for name,m in [('conversion','converted'),('night orders per user','night_orders'),('night var. CM per user','night_var_cm'),('all-day var. CM per user','total_var_cm')]:
    rows[name] = compare(fd[m], ct[m])
# AOV and CM per order: compare per-converter averages (user is the randomised unit)
for name,m in [('night AOV (converters)','night_gmv'),('night CM per order (converters)','night_var_cm')]:
    a,b = fd[fd.converted==1], ct[ct.converted==1]; rows[name] = compare(a[m]/a.night_orders, b[m]/b.night_orders)
save(pd.DataFrame(rows).T, 'experiment')
x = rows['night orders per user']
answers['Q12 night orders/user free, control, lift'] = f"{x['free']:.4f}, {x['control']:.4f}, {x['lift_pct']:.2f}%"
nw = s[s.night].groupby(['week','experiment_group']).size().unstack()
nw['free_per_user'] = nw.free_delivery/len(fd); nw['control_per_user'] = nw.control/len(ct)
nw['lift_pct'] = 100*(nw.free_per_user/nw.control_per_user-1); nw['days'] = wk.sort_index()
save(nw, 'experiment_weekly')

# ---------- bonus ----------
night_users = set(post.index); day = o[~o.night]
pre_w, post_w = (LAUNCH-o.ts.min().normalize()).days/7, nights/7
a = day[~day.since].groupby('customer_id').size(); b = day[day.since].groupby('customer_id').size()
h = pd.DataFrame(index=u.index); h['pre_per_week']=a.reindex(u.index).fillna(0)/pre_w; h['post_per_week']=b.reindex(u.index).fillna(0)/post_w
h['night_user'] = h.index.isin(night_users); save(h.groupby('night_user').mean(), 'bonus_day_orders')
daily = s[s.night].groupby(s.ts.dt.normalize()).size().asfreq('D', fill_value=0)
def forecast(hist, horizon):   # last-28-day level by weekday
    m = hist.tail(28).groupby(hist.tail(28).index.dayofweek).mean()
    idx = pd.date_range(hist.index[-1]+pd.Timedelta(days=1), periods=horizon)
    return pd.Series([m[i.dayofweek] for i in idx], index=idx)
test = forecast(daily[:-28], 28); mape = (abs(test-daily[-28:])/daily[-28:]).mean()*100
print('\nforecast holdout MAPE %', round(mape,1))
f = forecast(daily, 28); save(f.groupby((np.arange(28)//7)+1).sum().rename('night_orders').rename_axis('week_ahead').to_frame(), 'bonus_forecast')

save(pd.Series(answers, name='answer').to_frame(), 'answers')
cols = ['order_id','customer_id','store_id','city','ts','week','hour_band','night','experiment_group','gmv','refund','revenue','rider_cost','packaging','store_cost','margin','on_time']
o[cols].to_csv('data/orders_clean.csv.gz', index=False)
