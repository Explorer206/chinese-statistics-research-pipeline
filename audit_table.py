import pandas as pd

df = pd.read_csv("data/processed/structured_table.csv")
ocr = pd.read_csv("data/processed/ocr_baseline.csv")

# Inspect categories, indicators and units
print("\nALL INDICATORS AND UNITS:\n")

print(
    df[
        ["row_id", "category", "indicator",
         "unit", "unit_source"]
    ].to_string(index=False)
)

# Check missing units
print("\nMISSING UNITS:")
print(df["unit"].isna().sum())

# Check duplicate indicators within categories
print("\nDUPLICATE INDICATORS:")

duplicates = df[
    df.duplicated(
        subset=["category", "indicator"],
        keep=False
    )
]

print(duplicates.to_string(index=False))

# Inspect elements excluded by the lower boundary
print("\nELEMENTS BELOW Y = 4500:")

excluded = ocr[ocr["y_center"] > 4500]

print(
    excluded[
        ["text", "x_center", "y_center"]
    ]
    .sort_values(["y_center", "x_center"])
    .to_string(index=False)
)