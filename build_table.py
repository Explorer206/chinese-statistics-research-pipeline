
import pandas as pd
import re
from sklearn.cluster import DBSCAN
from pathlib import Path

# Load OCR results
df = pd.read_csv(
    "data/processed/ocr_baseline.csv",
    dtype={"text": str},
    keep_default_na=False
)

df["element_id"] = df.index

# Select table body
df = df[df["y_center"].between(150, 4600)].copy()

# Step 1: Row clustering
df["row_cluster"] = DBSCAN(
    eps=8,
    min_samples=1
).fit_predict(df[["y_center"]])

# Step 2: Column positions
column_positions = {
    "value_1978": 379.78,
    "value_2000": 474.94,
    "value_2023": 569.76,
    "value_2024": 664.85,
    "index_1978": 760.34,
    "index_2000": 855.06,
    "index_2023": 950.63,
    "avg_growth_1979_2024": 1046.41,
    "avg_growth_2001_2024": 1139.00
}

# Assign a numeric element to its nearest column
def assign_column(x):
    column = min(
        column_positions,
        key=lambda c: abs(column_positions[c] - x)
    )

    distance = abs(column_positions[column] - x)

    if distance > 20:
        return None

    return column


def is_numeric(text):
    return bool(
        re.fullmatch(r"[+-]?\d+(?:\.\d+)?", text)
    )


def is_unit(text):
    return bool(
        re.fullmatch(r"[\(（].+[\)）]", text)
    )


# Step 3: Sort row clusters vertically
row_order = (
    df.groupby("row_cluster")["y_center"]
    .mean()
    .sort_values()
    .index
)

records = []
issues = []

current_category = ""
category_unit = ""
current_unit = ""

# Step 4: Reconstruct each row
for row_id, cluster_id in enumerate(row_order, start=1):

    group = df[df["row_cluster"] == cluster_id]
    group = group.sort_values("x_center")

    labels = []
    units = []
    values = {}
    source_ids = []

    for _, element in group.iterrows():

        text = element["text"].strip()
        x = element["x_max"]

        source_ids.append(str(element["element_id"]))

        if is_numeric(text) and x > 300:

            column = assign_column(x)

            if column is None:
                issues.append({
                    "row_id": row_id,
                    "text": text,
                    "reason": "Unassigned numeric element"
                })

            elif column in values:
                issues.append({
                    "row_id": row_id,
                    "text": text,
                    "reason": f"Duplicate column: {column}"
                })

            else:
                values[column] = float(text)

        elif x < 300:

            if is_unit(text):
                units.append(text.strip("()（）"))
            else:
                labels.append(text)

        else:
            issues.append({
                "row_id": row_id,
                "text": text,
                "reason": "Unexpected element"
            })

    label = " ".join(labels)
    explicit_unit = " ".join(units)

    # Detect potential section headers
    if not values:

        if label:
            current_category = label
            category_unit = explicit_unit
            current_unit = category_unit

            issues.append({
                "row_id": row_id,
                "text": label,
                "reason": "Inferred section header"
            })

        continue

    # Update measurement unit
    if explicit_unit:
        current_unit = explicit_unit

    # Create structured record
    record = {
        "row_id": row_id,
        "category": current_category,
        "indicator": label,
        "unit": current_unit,
        "unit_source": (
            "explicit" if explicit_unit
            else "inherited" if current_unit
            else "unknown"
        ),
        "source_element_ids": ",".join(source_ids)
    }

    # Preserve missing cells
    for column in column_positions:
        record[column] = values.get(column, None)

    records.append(record)

# Step 5: Create structured dataset
result = pd.DataFrame(records)

output_dir = Path("data/processed")
output_dir.mkdir(parents=True, exist_ok=True)

result.to_csv(
    output_dir / "structured_table.csv",
    index=False,
    encoding="utf-8-sig"
)

issues_df = pd.DataFrame(
    issues,
    columns=["row_id", "text", "reason"]
)

issues_df.to_csv(
    output_dir / "reconstruction_issues.csv",
    index=False,
    encoding="utf-8-sig"
)

print("Reconstructed indicators:", len(result))
print("Detected categories:", result["category"].nunique())
print("Reconstruction issues:", len(issues_df))

print("\nFirst 20 indicators:")

print(
    result[
        [
            "category",
            "indicator",
            "unit",
            "value_1978",
            "value_2000",
            "value_2023",
            "value_2024"
        ]
    ].head(20).to_string(index=False)
)

print("\nMissing values per column:")
print(result[list(column_positions)].isna().sum())

print("\nReconstruction issues:")
print(issues_df.to_string(index=False))
