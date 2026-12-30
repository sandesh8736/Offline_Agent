
import fitz
from docx import Document as DocxDocument


def extract_pdf(path: str):
    pages = []

    with fitz.open(path) as pdf:
        for page_number, page in enumerate(pdf, start=1):
            text = page.get_text()

            if text.strip():
                pages.append({
                    "page_number": page_number,
                    "text": text
                })

    return pages


def extract_docx(path: str):
    doc = DocxDocument(path)

    text = "\n".join(
        paragraph.text
        for paragraph in doc.paragraphs
        if paragraph.text.strip()
    )

    return [{
        "page_number": None,
        "text": text
    }]


def extract_txt(path: str):
    with open(path, "r", encoding="utf-8-sig") as file:
        text = file.read()

    return [{
        "page_number": None,
        "text": text
    }]


def extract_document(path: str, file_type: str):
    if file_type == "pdf":
        return extract_pdf(path)

    if file_type == "docx":
        return extract_docx(path)

    if file_type == "txt":
        return extract_txt(path)

    raise ValueError("Unsupported document type")
