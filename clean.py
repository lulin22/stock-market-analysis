import polars as pl
import re
pl.Config.set_tbl_cols(-1)

url = "https://raw.githubusercontent.com/gchandra10/filestorage/refs/heads/main/stock_market.csv"
df = pl.read_csv(url)

print(f"Shape: {df.shape}")
print(df.head())
print(df.schema)
print(df.null_count())
for col in df.columns:
    print(f"\n{col}:")
    print(df[col].value_counts().sort('count', descending=True))



# Step 1: Normalize Schema

# Convert headers to snake_case
def to_snake_case(text):
    text = re.sub(r'[^\w\s]', '', text)
    text = re.sub(r'\s+', '_', text)
    return text.lower().strip('_')

df = df.rename({col: to_snake_case(col) for col in df.columns})

# Trim whitespace, standardize text case, and standardize nulls
null_values = ["", "NA", "N/A", "na", "null", "-"]
for col in df.columns:
    df = df.with_columns([
        pl.col(col).str.strip_chars()           # Trim whitespace
        .str.to_lowercase()                      # Standardize to lowercase
        .replace(null_values, None)              # Standardize nulls
        .alias(col)
    ])

df = df.with_columns([
    pl.when(pl.col('validated').is_in(['yes', 'y']))
    .then(True)
    .when(pl.col('validated').is_in(['no', 'n']))
    .then(False)
    .otherwise(None)
    .alias('validated')
])


# Fix date format to yyyy-MM-dd
df = df.with_columns([
    pl.col('trade_date').str.to_date('%m/%d/%Y').alias('trade_date')
])

# Step 2: Define Target Schema

# Convert to proper types
df = df.with_columns([
    pl.col('open_price').cast(pl.Float64),
    pl.col('close_price').cast(pl.Float64),
    pl.col('volume').cast(pl.Int64),
])

# Deduplicate
df = df.unique()

# Save as parquet
df.write_parquet('cleaned.parquet', compression='snappy')

print(f"✅ Cleaned! Shape: {df.shape}")
print(df.head())
for col in df.columns:
    print(f"\n{col}:")
    print(df[col].value_counts().sort('count', descending=True))

# Check final schema
print("\n" + "="*60)
print("FINAL SCHEMA")
print("="*60)
for col, dtype in df.schema.items():
    print(f"  {col}: {dtype}")