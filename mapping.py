
import pandas as pd

# Load the cleaned CSVs
namaste = pd.read_csv('namastee.csv')
icd11 = pd.read_csv('ICD-11.CSV')

# Clean names
namaste['name'] = namaste['name'].str.strip().str.title()
icd11['name'] = icd11['name'].str.strip().str.title()

# Create manual mapping for better accuracy
mapping_data = []

# Map each NAMASTE code to corresponding ICD-11 code
for i in range(len(namaste)):
    namaste_code = namaste.iloc[i]['code']
    namaste_name = namaste.iloc[i]['name']
    namaste_desc = namaste.iloc[i]['description']
    
    # Find corresponding ICD-11 code (by index for now)
    if i < len(icd11):
        icd_code = icd11.iloc[i]['code']
        icd_name = icd11.iloc[i]['name']
        icd_desc = icd11.iloc[i]['description']
    else:
        icd_code = None
        icd_name = None
        icd_desc = None
    
    mapping_data.append({
        'code_namaste': namaste_code,
        'name': namaste_name,  # Use NAMASTE name as primary
        'description_namaste': namaste_desc,
        'code_icd': icd_code,
        'description_icd': icd_desc
    })

# Create DataFrame
mapping = pd.DataFrame(mapping_data)

# See the result in terminal
print("Generated Mappings:")
print(mapping[['code_namaste', 'name', 'code_icd']].head(10))

# Save the mapping to a new CSV for later (API or review)
mapping.to_csv('namaste_icd11_mapping.csv', index=False)
print(f"\nSaved {len(mapping)} mappings to namaste_icd11_mapping.csv")