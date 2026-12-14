import pandas as pd
from sklearn.cluster import DBSCAN

# Load OCR results
df = pd.read_csv(
    "data/processed/ocr_baseline.csv",
    dtype={"text": str},
    keep_default_na=False
)

# Select numeric elements from the table body
numeric = df[
    df["text"].str.fullmatch(r"[+-]?\d+(?:\.\d+)?")
    & df["y_center"].between(150, 4500)
].copy()

# Cluster numbers by their right boundary
model = DBSCAN(
    eps=5,
    min_samples=3
)

numeric["column_cluster"] = model.fit_predict(
    numeric[["x_max"]]
)

# Summarize detected columns
summary = numeric.groupby("column_cluster").agg(
    element_count=("text", "count"),
    x_min=("x_max", "min"),
    x_max=("x_max", "max"),
    x_mean=("x_max", "mean")
)

summary = summary.sort_values("x_mean")

print("Detected column clusters:")
print(summary.to_string())

# Inspect column headers separately
headers = df[df["y_center"] < 150]

print("\nTable headers:")
print(
    headers[
        ["text", "x_center", "x_max", "y_center"]
    ]
    .sort_values(["y_center", "x_center"])
    .to_string(index=False)
)

numeric.to_csv(
    "data/processed/column_analysis.csv",
    index=False,
    encoding="utf-8-sig"
)