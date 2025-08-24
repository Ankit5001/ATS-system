# core/parser.py
import io
import streamlit as st

try:
    import pdfplumber
except ImportError:
    pdfplumber = None

try:
    import docx2txt
except ImportError:
    docx2txt = None


def read_txt(file_bytes: bytes) -> str:
    """Read plain text files"""
    return file_bytes.decode("utf-8", errors="ignore")


def read_pdf(file_bytes: bytes) -> str:
    """Extract text from PDF"""
    if not pdfplumber:
        raise ImportError("pdfplumber not installed. Run: pip install pdfplumber")

    text = ""
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            text += page.extract_text() or ""  # handle pages with no text
    return text.strip()


def read_docx(file_bytes: bytes) -> str:
    """Extract text from DOCX"""
    if not docx2txt:
        raise ImportError("docx2txt not installed. Run: pip install docx2txt")

    # docx2txt expects a path, so we write to temp file
    import tempfile, os
    with tempfile.NamedTemporaryFile(delete=False, suffix=".docx") as tmp:
        tmp.write(file_bytes)
        tmp_path = tmp.name
    try:
        text = docx2txt.process(tmp_path)
    finally:
        os.remove(tmp_path)
    return text.strip()


def parse_resume(uploaded_file) -> str:
    """Decide parser based on file type"""
    file_bytes = uploaded_file.read()
    name = uploaded_file.name.lower()

    if name.endswith(".pdf"):
        return read_pdf(file_bytes)
    elif name.endswith(".docx"):
        return read_docx(file_bytes)
    elif name.endswith(".txt"):
        return read_txt(file_bytes)
    else:
        raise ValueError("Unsupported file format. Please upload PDF, DOCX, or TXT.")
