from paddleocr import PaddleOCR
from pathlib import Path
from PIL import Image

# Prepare image
image_path = Path("data/raw/C01-02.jpg")

image = Image.open(image_path).convert("RGB")
png_path = image_path.with_suffix(".png")
image.save(png_path)

# Initialize OCR
ocr = PaddleOCR(
    lang="ch",
    device="cpu",
    enable_mkldnn=False,
    use_doc_orientation_classify=False,
    use_doc_unwarping=False,
    use_textline_orientation=False
)

# Recognize text
results = ocr.predict(input=str(png_path))

# Save OCR results
output_dir = Path("data/ocr")
output_dir.mkdir(parents=True, exist_ok=True)

for result in results:
    result.print()
    result.save_to_img(str(output_dir))
    result.save_to_json(str(output_dir))