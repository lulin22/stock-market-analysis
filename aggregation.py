import polars as pl

df = pl.read_parquet('cleaned.parquet')

# Agg1: Daily avg close by ticker
agg1 = df.group_by(['trade_date', 'ticker']).agg(
    pl.col('close_price').mean().alias('avg_close_price')
).sort(['trade_date', 'ticker'])
agg1.write_parquet('agg1.parquet')

# Agg2: Avg volume by sector
agg2 = df.group_by('sector').agg(
    pl.col('volume').mean().alias('avg_volume')
).sort('avg_volume', descending=True)
agg2.write_parquet('agg2.parquet')

# Agg3: Daily return by ticker
agg3 = df.sort(['ticker', 'trade_date']).with_columns([
    ((pl.col('close_price') - pl.col('open_price')) / pl.col('open_price') * 100)
    .alias('daily_return_pct')
]).select(['trade_date', 'ticker', 'daily_return_pct'])
agg3.write_parquet('agg3.parquet')