import os

from pypdf import PdfReader
from pdf2image import convert_from_path
import pytesseract


# ---------------------------------------------------------
# Tesseract configuration
# ---------------------------------------------------------

TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

if os.path.exists(TESSERACT_PATH):
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH


# ---------------------------------------------------------
# Text extraction using pypdf
# ---------------------------------------------------------

def extract_text_with_pypdf(file_path: str) -> str:
    """
    Extract text from a normal text-based PDF.
    """

    reader = PdfReader(file_path)

    extracted_text = []

    for page in reader.pages:

        text = page.extract_text()

        if text:
            extracted_text.append(text)

    return "\n".join(extracted_text).strip()


# ---------------------------------------------------------
# OCR extraction for scanned PDFs
# ---------------------------------------------------------

def extract_text_with_ocr(file_path: str) -> str:
    """
    Extract text from scanned/image-based PDF using OCR.
    """

    images = convert_from_path(
        file_path,
        dpi=200
    )

    extracted_text = []

    for image in images:

        text = pytesseract.image_to_string(
            image
        )

        if text:
            extracted_text.append(text)

    return "\n".join(extracted_text).strip()


# ---------------------------------------------------------
# Main PDF extraction function
# ---------------------------------------------------------

def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract readable text from a PDF resume.

    Strategy:

    1. Try normal PDF text extraction using pypdf.
    2. If insufficient text is found, automatically use OCR.
    """

    if not os.path.exists(file_path):

        raise FileNotFoundError(
            f"PDF file not found: {file_path}"
        )

    # -----------------------------------------------------
    # First attempt: normal PDF text extraction
    # -----------------------------------------------------

    try:

        extracted_text = extract_text_with_pypdf(
            file_path
        )

    except Exception:

        extracted_text = ""

    # -----------------------------------------------------
    # If useful text exists, return it
    # -----------------------------------------------------

    if extracted_text and len(
        extracted_text.strip()
    ) >= 50:

        return extracted_text.strip()

    # -----------------------------------------------------
    # Second attempt: OCR
    # -----------------------------------------------------

    try:

        ocr_text = extract_text_with_ocr(
            file_path
        )

    except Exception as error:

        raise ValueError(
            "Could not extract readable text from "
            "the PDF using normal extraction or OCR."
        ) from error

    if not ocr_text:

        raise ValueError(
            "No readable text was found in the PDF."
        )

    return ocr_text.strip()