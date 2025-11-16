import streamlit as st
import polars as pl
import plotly.express as px

agg1 = pl.read_parquet('agg1.parquet')
agg2 = pl.read_parquet('agg2.parquet')
agg3 = pl.read_parquet('agg3.parquet')

st.title("Stock Dashboard")

# Filters
date_range = st.sidebar.date_input("Date Range", value=(agg1['trade_date'].min(), agg1['trade_date'].max()))
tickers = st.sidebar.multiselect("Tickers", options=agg1['ticker'].drop_nulls().unique().to_list())

# Apply filters
if len(date_range) == 2:
    agg1 = agg1.filter((pl.col('trade_date') >= date_range[0]) & (pl.col('trade_date') <= date_range[1]))
    agg3 = agg3.filter((pl.col('trade_date') >= date_range[0]) & (pl.col('trade_date') <= date_range[1]))
if tickers:
    agg1 = agg1.filter(pl.col('ticker').is_in(tickers))
    agg3 = agg3.filter(pl.col('ticker').is_in(tickers))

# Charts
st.plotly_chart(px.line(agg1.to_pandas(), x='trade_date', y='avg_close_price', color='ticker'))
st.plotly_chart(px.bar(agg2.to_pandas(), x='sector', y='avg_volume'))
st.plotly_chart(px.line(agg3.to_pandas(), x='trade_date', y='daily_return_pct', color='ticker'))