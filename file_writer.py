import io
from docx import Document
from docx.shared import Pt, Inches
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


def _set_paragraph_spacing(para, space_before=0, space_after=8):
    fmt = para.paragraph_format
    fmt.space_before = Pt(space_before)
    fmt.space_after = Pt(space_after)
    fmt.line_spacing = Pt(14)


def write_docx(text: str, original_filename: str = "") -> bytes:
    doc = Document()

    # Page margins
    section = doc.sections[0]
    section.top_margin    = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin   = Inches(1.25)
    section.right_margin  = Inches(1.25)

    # Default style
    style = doc.styles['Normal']
    style.font.name = 'Calibri'
    style.font.size = Pt(11)

    paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]

    for para_text in paragraphs:
        p = doc.add_paragraph(para_text)
        p.style = doc.styles['Normal']
        _set_paragraph_spacing(p)

    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf.read()
