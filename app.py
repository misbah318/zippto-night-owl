import pandas as pd, streamlit as st
st.set_page_config(page_title='Zippto Night Owl', layout='wide')
@st.cache_data
def load():
    return pd.read_csv('data/orders_clean.csv.gz', parse_dates=['ts'])
d = load()
st.title('Zippto Night Owl dashboard')
since = st.sidebar.checkbox('Since night launch only (28 Sep)', True)
if since: d = d[d.ts >= '2026-09-28']
for col, label in [('city','City'),('hour_band','Hour band'),('week','Week'),('experiment_group','Experiment group')]:
    pick = st.sidebar.multiselect(label, sorted(d[col].dropna().unique()))
    if pick: d = d[d[col].isin(pick)]
if d.empty: st.warning('No orders match these filters.'); st.stop()
per = d.groupby('customer_id').size()
vals = [('Orders', f'{len(d):,}'), ('GMV ₹', f'{d.gmv.sum()/1e6:,.2f}M'), ('AOV ₹', f'{d.gmv.mean():,.0f}'),
        ('Margin/order ₹', f'{d.margin.mean():,.2f}'), ('Repeat rate', f'{(per>=2).mean():.1%}'), ('On-time', f'{d.on_time.mean():.1%}')]
for c,(k,v) in zip(st.columns(6), vals): c.metric(k, v)
def summary(by):
    g = d.groupby(by)
    t = g.agg(orders=('order_id','size'), gmv=('gmv','sum'), aov=('gmv','mean'), margin_per_order=('margin','mean'), on_time_pct=('on_time','mean'))
    t['on_time_pct'] *= 100
    n = d.groupby([by,'customer_id']).size()
    t['repeat_pct'] = (n>=2).groupby(level=0).mean()*100
    return t
wk = summary('week')
for c, m in zip(st.columns(2)*3, ['orders','gmv','aov','margin_per_order','repeat_pct','on_time_pct']):
    c.subheader(m.replace('_',' ').title() + ' by week'); c.line_chart(wk[m])
st.subheader('Compare'); by = st.radio('Group by', ['city','hour_band','experiment_group'], horizontal=True)
st.dataframe(summary(by).round(2))
st.subheader('Drill down: city → store → orders')
city = st.selectbox('City', sorted(d.city.unique())); d = d[d.city == city]
st.dataframe(summary('store_id').round(2))
store = st.selectbox('Store', sorted(d.store_id.unique()))
st.dataframe(d[d.store_id == store].sort_values('ts', ascending=False).head(500))
st.caption('Night store cost is spread over each city-week’s night orders, so empty store-nights are included. Repeat rate = customers with 2+ orders within the current selection.')
