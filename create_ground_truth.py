import pandas as pd
import re
from pathlib import Path

# Load baseline OCR results
df = pd.read_csv("data/processed/ocr_baseline.csv")

# Preserve original OCR element IDs
df["element_id"] = df.index

# Classify recognized elements
def classify_text(text):
    text = str(text).strip()

    if re.fullmatch(r"[+-]?\d+(?:\.\d+)?", text):
        return "numeric"

    if re.fullmatch(r"[\(（].+[\)）]", text):
        return "unit"

    if re.search(r"[\u4e00-\u9fff]", text):
        return "chinese"

    return "other"


df["category"] = df["text"].apply(classify_text)

# Exclude table headers and footnotes
df = df[df["y_center"].between(150, 4500)]

# Stratified sampling
sample_sizes = {
    "numeric": 60,
    "chinese": 30,
    "unit": 10
}

samples = []

for category, size in sample_sizes.items():
    subset = df[df["category"] == category]

    sample = subset.sample(
        n=min(size, len(subset)),
        random_state=42
    )

    samples.append(sample)

ground_truth = pd.concat(samples)

# Sort by position in the original document
ground_truth = ground_truth.sort_values(
    ["y_center", "x_center"]
)

ground_truth = ground_truth.rename(
    columns={"text": "ocr_text"}
)

# Columns for manual annotation
ground_truth["ground_truth"] = ""
ground_truth["verified"] = False

# Save annotation dataset
columns = [
    "element_id",
    "category",
    "ocr_text",
    "ground_truth",
    "verified",
    "confidence",
    "x_min",
    "y_min",
    "x_max",
    "y_max"
]

output_dir = Path("data/evaluation")
output_dir.mkdir(parents=True, exist_ok=True)

ground_truth[columns].to_csv(
    output_dir / "ground_truth.csv",
    index=False,
    encoding="utf-8-sig"
)

print("Sample size:", len(ground_truth))
print(ground_truth["category"].value_counts())
print("Ground truth dataset created.")