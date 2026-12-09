# export_utils.py
import re
import io


def parse_explanation_to_blocks(text):
    """
    Parse the AI's markdown-ish explanation text into a list of blocks:
    [{"type": "heading", "text": ...}, {"type": "bullet", "text": ...}, {"type": "paragraph", "text": ...}]
    Used as a shared structure for PDF/DOCX/PPTX export.
    """
    blocks = []
    for raw_line in text.split("\n"):
        line = raw_line.strip()
        if not line:
            continue

        line = line.replace("**", "")  # strip markdown bold markers

        heading_match = re.match(r"^#{1,6}\s*(.+)", line)
        if heading_match:
            blocks.append({"type": "heading", "text": heading_match.group(1).strip()})
            continue

        bullet_match = re.match(r"^(?:\d+[\.\)]|[-*•])\s*(.+)", line)
        if bullet_match:
            blocks.append({"type": "bullet", "text": bullet_match.group(1).strip()})
            continue

        blocks.append({"type": "paragraph", "text": line})

    return blocks


def export_to_docx(topic, style, explanation):
    from docx import Document
    from docx.shared import Pt, RGBColor

    doc = Document()

    title = doc.add_heading(topic, level=0)
    subtitle = doc.add_paragraph(f"Style: {style}")
    subtitle.runs[0].italic = True

    blocks = parse_explanation_to_blocks(explanation)
    for block in blocks:
        if block["type"] == "heading":
            doc.add_heading(block["text"], level=2)
        elif block["type"] == "bullet":
            doc.add_paragraph(block["text"], style="List Bullet")
        else:
            doc.add_paragraph(block["text"])

    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer


def export_to_pdf(topic, style, explanation):
    from reportlab.lib.pagesizes import LETTER
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, ListFlowable, ListItem
    from reportlab.lib.units import inch

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=LETTER,
                             topMargin=0.7 * inch, bottomMargin=0.7 * inch)

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleStyle", parent=styles["Title"], fontSize=22)
    subtitle_style = ParagraphStyle("SubtitleStyle", parent=styles["Normal"], textColor="#6B7280", spaceAfter=16)
    heading_style = ParagraphStyle("HeadingStyle", parent=styles["Heading2"], spaceBefore=12, spaceAfter=6)
    body_style = ParagraphStyle("BodyStyle", parent=styles["Normal"], spaceAfter=6, leading=16)

    story = [
        Paragraph(topic, title_style),
        Paragraph(f"Style: {style}", subtitle_style),
    ]

    blocks = parse_explanation_to_blocks(explanation)
    bullet_buffer = []

    def flush_bullets():
        if bullet_buffer:
            items = [ListItem(Paragraph(b, body_style)) for b in bullet_buffer]
            story.append(ListFlowable(items, bulletType="bullet"))
            bullet_buffer.clear()

    for block in blocks:
        if block["type"] == "heading":
            flush_bullets()
            story.append(Paragraph(block["text"], heading_style))
        elif block["type"] == "bullet":
            bullet_buffer.append(block["text"])
        else:
            flush_bullets()
            story.append(Paragraph(block["text"], body_style))

    flush_bullets()

    doc.build(story)
    buffer.seek(0)
    return buffer


def export_to_pptx(topic, style, explanation, max_bullets_per_slide=6):
    from pptx import Presentation
    from pptx.util import Inches, Pt

    prs = Presentation()

    # Title slide
    title_slide = prs.slides.add_slide(prs.slide_layouts[0])
    title_slide.shapes.title.text = topic
    title_slide.placeholders[1].text = f"Style: {style}"

    blocks = parse_explanation_to_blocks(explanation)

    # Group blocks into slides: each heading starts a new slide;
    # bullets/paragraphs accumulate under the current slide's content.
    slides_content = []
    current_title = "Overview"
    current_lines = []

    def push_slide():
        if current_lines:
            slides_content.append((current_title, list(current_lines)))

    for block in blocks:
        if block["type"] == "heading":
            push_slide()
            current_title = block["text"]
            current_lines = []
        else:
            current_lines.append(block["text"])
            if len(current_lines) >= max_bullets_per_slide:
                push_slide()
                current_lines = []
    push_slide()

    if not slides_content:
        slides_content = [("Summary", ["No structured content detected."])]

    bullet_layout = prs.slide_layouts[1]
    for slide_title, lines in slides_content:
        slide = prs.slides.add_slide(bullet_layout)
        slide.shapes.title.text = slide_title
        body = slide.placeholders[1].text_frame
        body.clear()
        for i, line in enumerate(lines):
            p = body.paragraphs[0] if i == 0 else body.add_paragraph()
            p.text = line
            p.font.size = Pt(18)

    buffer = io.BytesIO()
    prs.save(buffer)
    buffer.seek(0)
    return buffer
