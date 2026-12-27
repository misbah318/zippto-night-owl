import altair as alt
import pandas as pd, streamlit as st
st.set_page_config(page_title='Zippto Night Owl', layout='wide')
@st.cache_data
def load():
    return pd.read_csv('data/orders_clean.csv.gz', parse_dates=['ts'])
d = load()
st.title('Zippto Night Owl dashboard')
st.error('**Decision:** Stop free night delivery. Close nights in Hyderabad and Gurugram. Test Bengaluru and Mumbai for 6 more weeks.  \n_Based on all cities and groups since launch; filters do not change this line._')
since = st.sidebar.checkbox('Since night launch only (28 Sep)', True)
if since: d = d[d.ts >= '2026-09-28']
base = d
for col, label in [('city','City'),('hour_band','Hour band'),('week','Week'),('experiment_group','Experiment group')]:
    pick = st.sidebar.multiselect(label, sorted(d[col].dropna().unique()))
    if pick:
        d = d[d[col].isin(pick)]
        if col != 'hour_band': base = base[base[col].isin(pick)]
if d.empty: st.warning('No orders match these filters.'); st.stop()
st.subheader('Night vs day')
st.caption('Follows the city, week and group filters (not hour band).')
night = base.hour_band == '00-04 night'
for col, name, part in zip(st.columns(2), ['🌙 Night (00–04)', '☀️ Day'], [base[night], base[~night]]):
    with col.container(border=True):
        st.markdown(f'**{name}**')
        a, b, c = st.columns(3)
        if part.empty: st.write('No orders'); continue
        m = part.margin.mean()
        a.markdown(f"Margin / order\n### :{'red' if m < 0 else 'green'}[{'−' if m < 0 else ''}₹{abs(m):,.2f}]")
        b.markdown(f'Order value\n### ₹{part.gmv.mean():,.0f}')
        c.markdown(f'On-time\n### {part.on_time.mean():.1%}')
st.subheader('Margin per order by city')
cm = base.assign(period=night.map({True:'Night', False:'Day'})).groupby(['city','period'], as_index=False).margin.mean()
for col, p in zip(st.columns(2), ['Night', 'Day']):
    bars = alt.Chart(cm[cm.period == p], title=p).mark_bar().encode(
        x=alt.X('city:N', title=None, axis=alt.Axis(labelAngle=0)), y=alt.Y('margin:Q', title='₹ per order'),
        color=alt.condition('datum.margin < 0', alt.value('#D62728'), alt.value('#4F46E5')),
        tooltip=['city', alt.Tooltip('margin:Q', format='.2f')])
    col.altair_chart(bars)
st.subheader('Selected orders')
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
TITLES = {'orders':'Orders','gmv':'GMV (₹)','aov':'Order value (₹)','margin_per_order':'Margin per order (₹)','repeat_pct':'Repeat rate (%)','on_time_pct':'On-time (%)'}
for c, m in zip(st.columns(2)*3, ['orders','gmv','aov','margin_per_order','repeat_pct','on_time_pct']):
    c.subheader(TITLES[m] + ' by week'); c.line_chart(wk[m])
st.subheader('Compare'); by = st.radio('Group by', ['city','hour_band','experiment_group'], horizontal=True)
st.dataframe(summary(by).round(2))
st.subheader('Drill down: city → store → orders')
city = st.selectbox('City', sorted(d.city.unique())); d = d[d.city == city]
st.dataframe(summary('store_id').round(2))
store = st.selectbox('Store', sorted(d.store_id.unique()))
st.dataframe(d[d.store_id == store].sort_values('ts', ascending=False).head(500))
st.caption('Night store cost is spread over each city-week’s night orders, so empty store-nights are included. Repeat rate = customers with 2+ orders within the current selection.')
