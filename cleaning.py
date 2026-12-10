
import pandas as pd
import os

# Get project directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Dataset path
csv_path = os.path.join(BASE_DIR, "data", "Superstore.csv")

# Load dataset
print("Loading dataset...")

df = pd.read_csv(csv_path, encoding="latin1")

print("Original Shape:", df.shape)

# Remove duplicate rows
df.drop_duplicates(inplace=True)

# Remove rows with missing values
df.dropna(inplace=True)

# Remove unnecessary spaces from column names
df.columns = df.columns.str.strip()

# Convert date columns
df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")
df["Ship Date"] = pd.to_datetime(df["Ship Date"], errors="coerce")

# Remove rows with invalid dates
df.dropna(subset=["Order Date", "Ship Date"], inplace=True)

# Save cleaned dataset
output_path = os.path.join(BASE_DIR, "data", "cleaned_superstore.csv")

df.to_csv(output_path, index=False)

print("\nData Cleaning Completed!")
print("Cleaned Shape:", df.shape)
print("Saved File:", output_path)

print("\nFirst 5 Cleaned Rows:")
print(df.head())
