import pandas as pd
from sklearn.cluster import DBSCAN
from pathlib import Path

# Load OCR results
df = pd.read_csv(
    "data/processed/ocr_baseline.csv",
    dtype={"text": str},
    keep_default_na=False
)

# Preserve element IDs
df["element_id"] = df.index

# Exclude headers and footnotes
df = df[df["y_center"].between(150, 4500)].copy()

# Cluster elements by vertical position
model = DBSCAN(
    eps=8,
    min_samples=1
)

df["row_cluster"] = model.fit_predict(
    df[["y_center"]]
)

# Sort elements within each row
df = df.sort_values(
    ["y_center", "x_center"]
)

# Reconstruct rows
rows = []

for cluster_id, group in df.groupby("row_cluster"):

    group = group.sort_values("x_center")

    rows.append({
        "cluster_id": cluster_id,
        "y_center": group["y_center"].mean(),
        "element_count": len(group),
        "row_text": " | ".join(group["text"])
    })

rows_df = pd.DataFrame(rows)

rows_df = rows_df.sort_values(
    "y_center"
).reset_index(drop=True)

rows_df["row_id"] = rows_df.index + 1

# Save reconstructed rows
output_dir = Path("data/processed")

rows_df.to_csv(
    output_dir / "reconstructed_rows.csv",
    index=False,
    encoding="utf-8-sig"
)

print("Number of rows:", len(rows_df))

print("\nFirst 20 reconstructed rows:")

print(
    rows_df[["row_id", "row_text"]]
    .head(20)
    .to_string(index=False)
)