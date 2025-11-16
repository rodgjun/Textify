#!/usr/bin/env python3
"""
Batch Image & PDF → Text extractor
----------------------------------
* Drag & drop any number of images / PDFs into ./input/
* Run `python app.py`
* Results appear in ./output/ (one .txt per source or a merged file)
"""

import os
import argparse
from pathlib import Path
from typing import List

from PIL import Image
import pytesseract
from pdf2image import convert_from_path


# --------------------------------------------------------------------------- #
# CONFIGURATION
# --------------------------------------------------------------------------- #
INPUT_DIR = Path("input")
OUTPUT_DIR = Path("output")
MERGED_FILE = OUTPUT_DIR / "ALL_EXTRACTED.txt"
ONE_FILE_PER_SOURCE = True          # False → everything into MERGED_FILE

# Optional: Tesseract language(s) – e.g. "eng+fra"
TESSERACT_LANG = None               # None = default (eng)

# --------------------------------------------------------------------------- #
# HELPERS
# --------------------------------------------------------------------------- #
def ocr_image(img_path: Path) -> str:
    """Run Tesseract on a single image file."""
    print(f"  → OCR on {img_path.name}")
    img = Image.open(img_path)
    text = pytesseract.image_to_string(img, lang=TESSERACT_LANG)
    return text


def ocr_pdf(pdf_path: Path) -> str:
    """Convert PDF → images → OCR each page."""
    print(f"  → Converting {pdf_path.name} to images...")
    pages = convert_from_path(str(pdf_path))
    texts = []
    for i, page in enumerate(pages, start=1):
        print(f"    • Page {i}/{len(pages)}")
        txt = pytesseract.image_to_string(page, lang=TESSERACT_LANG)
        texts.append(f"--- PAGE {i} ---\n{txt}\n")
    return "\n".join(texts)


def process_file(file_path: Path) -> str:
    """Dispatch to the right OCR routine."""
    ext = file_path.suffix.lower()
    if ext in {".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".webp"}:
        return ocr_image(file_path)
    elif ext == ".pdf":
        return ocr_pdf(file_path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")


# --------------------------------------------------------------------------- #
# MAIN
# --------------------------------------------------------------------------- #
def main():
    parser = argparse.ArgumentParser(
        description="Batch extract text from images & PDFs"
    )
    parser.add_argument(
        "-m", "--merge", action="store_true",
        help="Force merging everything into a single output file"
    )
    parser.add_argument(
        "-s", "--separate", action="store_true",
        help="Force one .txt per source (default when not merging)"
    )
    args = parser.parse_args()

    merge = args.merge or not args.separate

    INPUT_DIR.mkdir(exist_ok=True)
    OUTPUT_DIR.mkdir(exist_ok=True)

    files = sorted([p for p in INPUT_DIR.iterdir() if p.is_file()])
    if not files:
        print("⚠️  No files found in ./input/ – drop some images/PDFs and run again.")
        return

    all_texts = []

    for f in files:
        try:
            text = process_file(f)
            if merge:
                all_texts.append(f"--- {f.name} ---\n{text}\n")
            else:
                out_path = OUTPUT_DIR / f"{f.stem}_extracted.txt"
                out_path.write_text(text, encoding="utf-8")
                print(f"✔ Saved → {out_path}")
        except Exception as e:
            print(f"✘ Error on {f.name}: {e}")

    if merge:
        merged_content = "\n".join(all_texts)
        MERGED_FILE.write_text(merged_content, encoding="utf-8")
        print(f"✔ Merged output → {MERGED_FILE}")

    print("\n🎉 Done!")


if __name__ == "__main__":
    main()