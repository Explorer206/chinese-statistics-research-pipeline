import streamlit as st
import pandas as pd
from PIL import Image
from pathlib import Path

# File paths
CSV_PATH = Path("data/evaluation/ground_truth.csv")
IMAGE_PATH = Path("data/raw/C01-02.jpg")

st.set_page_config(
    page_title="OCR Annotation Tool",
    layout="centered"
)

# Load data
df = pd.read_csv(
    CSV_PATH,
    dtype={
        "ocr_text": str,
        "ground_truth": str
    },
    keep_default_na=False
)

df["verified"] = (
    df["verified"].astype(str).str.lower() == "true"
)

image = Image.open(IMAGE_PATH)

# Calculate progress
total = len(df)
completed = int(df["verified"].sum())

st.title("OCR Annotation Tool")

st.progress(completed / total)
st.write(f"Verified: {completed} / {total}")

# Find the next unverified element
remaining = df.index[~df["verified"]].tolist()

if not remaining:
    st.success("All elements have been verified!")
    st.stop()

idx = remaining[0]
row = df.loc[idx]

st.subheader(f"Element {completed + 1} of {total}")

st.write("Category:", row["category"])
st.write("Element ID:", row["element_id"])

# Crop the original image
padding = 5

bbox = (
    max(0, int(row["x_min"]) - padding),
    max(0, int(row["y_min"]) - padding),
    min(image.width, int(row["x_max"]) + padding),
    min(image.height, int(row["y_max"]) + padding)
)

crop = image.crop(bbox)

# Enlarge the crop for easier reading
crop = crop.resize(
    (crop.width * 4, crop.height * 4),
    Image.Resampling.LANCZOS
)

st.subheader("Original image")
st.image(crop)

# OCR result
st.subheader("OCR prediction")
st.code(row["ocr_text"], language=None)

st.metric(
    "OCR confidence",
    f'{float(row["confidence"]):.2%}'
)

# Manual annotation
with st.form(key=f"annotation_{idx}"):

    corrected_text = st.text_input(
        "Correct transcription",
        value=row["ocr_text"]
    )

    submitted = st.form_submit_button(
        "Save and continue"
    )

    if submitted:
        df.at[idx, "ground_truth"] = corrected_text
        df.at[idx, "verified"] = True

        df.to_csv(
            CSV_PATH,
            index=False,
            encoding="utf-8-sig"
        )

        st.rerun()