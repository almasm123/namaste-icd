import pandas as pd

print("Pandas version:", pd.__version__)

# Load CSV files (make sure they exist in the same folder as main.py)
namaste = pd.read_csv("namastee.csv")
icd11 = pd.read_csv("ICD-11.CSV")

# Check columns first
print("Namaste columns:", namaste.columns)
print("ICD-11 columns:", icd11.columns)

# Clean names (only if column exists)
if "name" in namaste.columns:
    namaste["name"] = namaste["name"].astype(str).str.strip().str.title()
if "name" in icd11.columns:
    icd11["name"] = icd11["name"].astype(str).str.strip().str.title()

# Remove duplicates
if "code" in namaste.columns:
    namaste.drop_duplicates(subset=["code"], inplace=True)
if "code" in icd11.columns:
    icd11.drop_duplicates(subset=["code"], inplace=True)

# Preview first 5 rows
print("Namaste sample:\n", namaste)
print("ICD-11 sample:\n", icd11)

# Show statistics
print(f"\nTotal NAMASTE codes: {len(namaste)}")
print(f"Total ICD-11 codes: {len(icd11)}")
print(f"Data processing completed successfully!")