import pandas as pd
import json
from pathlib import Path

# Load manually verified data
df = pd.read_csv(
    "data/evaluation/ground_truth.csv",
    dtype=str,
    keep_default_na=False
)

# Select verified elements
df = df[df["verified"].str.lower() == "true"].copy()

if df.empty:
    raise ValueError("No verified elements found.")

# Exact match evaluation
df["correct"] = df["ocr_text"] == df["ground_truth"]

# Overall metrics
metrics = {
    "sample_size": len(df),
    "correct_predictions": int(df["correct"].sum()),
    "incorrect_predictions": int((~df["correct"]).sum()),
    "exact_match_accuracy": float(df["correct"].mean())
}

# Accuracy by category
category_metrics = df.groupby("category")["correct"].agg(
    ["count", "sum", "mean"]
)

category_metrics.columns = [
    "sample_size",
    "correct_predictions",
    "accuracy"
]

print("Overall results:")
print(json.dumps(metrics, indent=4))

print("\nResults by category:")
print(category_metrics)

# Save evaluation results
output_dir = Path("data/evaluation")

with open(
    output_dir / "metrics.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump(metrics, file, indent=4)

category_metrics.to_csv(
    output_dir / "category_metrics.csv"
)