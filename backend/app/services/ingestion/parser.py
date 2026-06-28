"""文档解析 — PDF/DOCX/XLSX/TXT"""

import io
from dataclasses import dataclass
from pathlib import Path

from docx import Document as DocxDocument
from openpyxl import load_workbook
from pypdf import PdfReader


@dataclass
class ParsedBlock:
    text: str
    page: int = 1


SUPPORTED_MIME = {
    "application/pdf": "pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": "docx",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": "xlsx",
    "text/plain": "txt",
}


def detect_type(filename: str, mime: str | None) -> str:
    ext = Path(filename).suffix.lower()
    mapping = {".pdf": "pdf", ".docx": "docx", ".xlsx": "xlsx", ".txt": "txt"}
    if ext in mapping:
        return mapping[ext]
    if mime and mime in SUPPORTED_MIME:
        return SUPPORTED_MIME[mime]
    return "txt"


def parse_pdf(data: bytes) -> list[ParsedBlock]:
    reader = PdfReader(io.BytesIO(data))
    blocks: list[ParsedBlock] = []
    for i, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            blocks.append(ParsedBlock(text=text.strip(), page=i))
    if not blocks and len(reader.pages) > 0:
        blocks.append(ParsedBlock(text="[扫描件PDF，需OCR处理]", page=1))
    return blocks


def parse_docx(data: bytes) -> list[ParsedBlock]:
    doc = DocxDocument(io.BytesIO(data))
    text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    return [ParsedBlock(text=text, page=1)] if text else []


def parse_xlsx(data: bytes) -> list[ParsedBlock]:
    wb = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    rows: list[str] = []
    for sheet in wb.worksheets:
        rows.append(f"## Sheet: {sheet.title}")
        for row in sheet.iter_rows(values_only=True):
            cells = [str(c) if c is not None else "" for c in row]
            if any(cells):
                rows.append("| " + " | ".join(cells) + " |")
    text = "\n".join(rows)
    return [ParsedBlock(text=text, page=1)] if text else []


def parse_txt(data: bytes) -> list[ParsedBlock]:
    text = data.decode("utf-8", errors="replace").strip()
    return [ParsedBlock(text=text, page=1)] if text else []


def parse_document(data: bytes, filename: str, mime: str | None = None) -> list[ParsedBlock]:
    doc_type = detect_type(filename, mime)
    parsers = {"pdf": parse_pdf, "docx": parse_docx, "xlsx": parse_xlsx, "txt": parse_txt}
    return parsers.get(doc_type, parse_txt)(data)
