import pandas as pd

file_path = "data/raw/laboratory_tests.csv"

# Extract: Read the CSV file
df = pd.read_csv(file_path)

print("\n--- Dataset Preview ---")
print(df.head())

print("\n--- Dataset Shape ---")
print("Rows:", df.shape[0])
print("Columns:", df.shape[1])

print("\n--- Column Names ---")
print(df.columns.tolist())

print("\n--- Missing Values ---")
print(df.isnull().sum())

print("\n--- Duplicate Records ---")
print(df.duplicated(subset=["record_id"]).sum())

print("\n--- Status Distribution ---")
print(df["status"].value_counts(dropna=False))

print("\n--- Data Types ---")
print(df.dtypes)
