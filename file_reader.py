import io
import re


def read_pdf(file_bytes: bytes) -> str:
    import pdfplumber
    parts = []
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            text = page.extract_text(x_tolerance=3, y_tolerance=3)
            if text:
                parts.append(text.strip())
    raw = '\n\n'.join(parts)
    return _clean_extracted(raw)


def read_docx(file_bytes: bytes) -> str:
    from docx import Document
    doc = Document(io.BytesIO(file_bytes))
    paras = []
    for para in doc.paragraphs:
        t = para.text.strip()
        if t:
            paras.append(t)
    return _clean_extracted('\n\n'.join(paras))


def read_txt(file_bytes: bytes) -> str:
    text = file_bytes.decode('utf-8', errors='replace')
    return _clean_extracted(text)


def _clean_extracted(text: str) -> str:
    # Collapse 3+ newlines to double newline (paragraph break)
    text = re.sub(r'\n{3,}', '\n\n', text)
    # Fix lines that were split mid-sentence by PDF line wrapping:
    # If a line ends without sentence-ending punctuation, join with next line
    text = re.sub(r'(?<![.!?])\n(?!\n)', ' ', text)
    # Collapse multiple spaces
    text = re.sub(r' {2,}', ' ', text)
    return text.strip()


def detect_file_type(filename: str) -> str:
    name = filename.lower()
    if name.endswith('.pdf'):
        return 'pdf'
    if name.endswith('.docx'):
        return 'docx'
    if name.endswith('.txt'):
        return 'txt'
    return 'unknown'
