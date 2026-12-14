import json
import pandas as pd
from pathlib import Path

# Load OCR results
input_path = Path("data/ocr/C01-02_res.json")

with open(input_path, encoding="utf-8") as file:
    data = json.load(file)

# Create a DataFrame
df = pd.DataFrame({
    "text": data["rec_texts"],
    "confidence": data["rec_scores"],
    "bbox": data["rec_boxes"]
})

# Extract coordinates
df[["x_min", "y_min", "x_max", "y_max"]] = (
    pd.DataFrame(df["bbox"].tolist(), index=df.index)
)

# Calculate center coordinates
df["x_center"] = (df["x_min"] + df["x_max"]) / 2
df["y_center"] = (df["y_min"] + df["y_max"]) / 2

# Flag low-confidence results
df["needs_review"] = df["confidence"] < 0.9

# Calculate summary statistics
print("Total recognized regions:", len(df))
print("Mean confidence:", df["confidence"].mean())
print("Median confidence:", df["confidence"].median())
print("Low-confidence regions:", df["needs_review"].sum())

print("\nLowest-confidence results:")
print(
    df[["text", "confidence"]]
    .sort_values("confidence")
    .head(15)
)

# Save results
output_dir = Path("data/processed")
output_dir.mkdir(parents=True, exist_ok=True)

df.to_csv(
    output_dir / "ocr_baseline.csv",
    index=False,
    encoding="utf-8-sig"
)

df[df["needs_review"]].to_csv(
    output_dir / "manual_review.csv",
    index=False,
    encoding="utf-8-sig"
)