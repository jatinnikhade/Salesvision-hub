
import pandas as pd
import numpy as np
from pathlib import Path

# Find the backend folder automatically
BASE_DIR = Path(__file__).resolve().parents[1]

# Dataset location
csv_path = BASE_DIR / "data" / "Superstore.csv"

print("Checking dataset location...")
print(csv_path)

# Check whether dataset exists
if not csv_path.exists():
    print("ERROR: CSV file not found!")
    print("Files available in data folder:")

    data_folder = BASE_DIR / "data"

    if data_folder.exists():
        for file in data_folder.iterdir():
            print(file.name)
    else:
        print("Data folder does not exist!")

    raise FileNotFoundError(csv_path)

# Load dataset
df = pd.read_csv(csv_path, encoding="latin1")

print("\nFIRST FIVE ROWS")
print(df.head())

print("\nDATASET INFORMATION")
df.info()

print("\nDATASET SHAPE")
print(df.shape)

print("\nMISSING VALUES")
print(df.isnull().sum())

print("\nDUPLICATE ROWS")
print(df.duplicated().sum())

print("\nDATASET LOADED SUCCESSFULLY!")

