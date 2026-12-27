import os
import shutil

from pypdf import PdfReader
from pdf2image import convert_from_path
import pytesseract


def extract_text_with_pypdf(file_path: str) -> str:
    reader = PdfReader(file_path)

    extracted_text = []

    for page in reader.pages:
        text = page.extract_text()

        if text:
            extracted_text.append(text)

    return "\n".join(extracted_text).strip()


def extract_text_with_ocr(file_path: str) -> str:
    images = convert_from_path(
        file_path,
        dpi=200
    )

    extracted_text = []

    for image in images:
        text = pytesseract.image_to_string(image)

        if text:
            extracted_text.append(text)

    return "\n".join(extracted_text).strip()


def extract_text_from_pdf(file_path: str) -> str:
    if not os.path.exists(file_path):
        raise FileNotFoundError("PDF file not found.")

    try:
        extracted_text = extract_text_with_pypdf(file_path)
    except Exception:
        extracted_text = ""

    if extracted_text and len(extracted_text) >= 50:
        return extracted_text

    # Cloud OCR is disabled by default to conserve resources.
    if os.getenv("ENABLE_OCR", "false").lower() != "true":
        raise ValueError(
            "This resume does not contain enough selectable text. "
            "Please upload a text-based PDF instead of a scanned PDF."
        )

    if not shutil.which("tesseract") or not shutil.which("pdftoppm"):
        raise ValueError(
            "OCR is unavailable on this server."
        )

    try:
        ocr_text = extract_text_with_ocr(file_path)
    except Exception as error:
        raise ValueError(
            "Could not extract readable text from the PDF."
        ) from error

    if not ocr_text:
        raise ValueError("No readable text was found in the PDF.")

    return ocr_text.strip()