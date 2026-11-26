# app/services/transform_report_service.py

from app.services.services_imports import *
from app.services.file_sanity_service import check_file_sanity
from app.services.user_service import get_user_by_id

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    HRFlowable,
    PageBreak
)
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from minio import Minio
from pathlib import Path
from dataclasses import dataclass
from typing import Optional, Set

import os
import re
import io
import tempfile
import logging

from pdf2docx import Converter

logger = logging.getLogger("transform_report_service")


FONT_DIR = Path(__file__).resolve().parents[1] / "fonts"

def strip_bucket_from_filepath(bucket_name: str, filepath: str) -> str:
    if filepath.startswith(f"{bucket_name}"):
        filepath = filepath[len(f"{bucket_name}/"):]
    return filepath


@dataclass
class PageBreakConfig:
    """
    Optional rules controlling where page breaks occur.
    All fields are optional.
    """
    break_before_headings: Optional[Set[str]] = None
    break_before_heading_levels: Optional[Set[int]] = None
    explicit_marker: str = "<!-- PAGEBREAK -->"


def transform(
    bucket_name: str,
    markdown_filepath: str,
    user_id: UUID,
    file_type: str,
    db: Session,
    report: Report,
    page_break_config: PageBreakConfig | None = None
):
    
    user: User = get_user_by_id(db, user_id, "SYSTEM", "SYSTEM", "SYSTEM")
    """
    Convert a markdown file in MinIO to a styled PDF or DOCX document
    and upload it back to MinIO.
    """

    if file_type not in ("pdf", "docx"):
        raise ValueError("file_type must be either 'pdf' or 'docx'")

    object_name = strip_bucket_from_filepath(bucket_name, markdown_filepath)
    
    storage: StorageProvider = get_storage()
    response = storage.retrieve_file(markdown_filepath)

    try:
        file_data = response.read()
        lines = file_data.decode("utf-8").splitlines()

        _register_fonts()

        styles = create_custom_styles()
        story = parse_markdown_to_story(
            lines=lines,
            styles=styles,
            page_break_config=page_break_config,
        )

        base_filename = Path(object_name).stem

        pdf_buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            pdf_buffer,
            pagesize=A4,
            rightMargin=40,
            leftMargin=40,
            topMargin=40,
            bottomMargin=40,
        )

        def metadata(canvas, _doc):
            set_pdf_metadata(
                canvas,
                author="Psodo",
                title=base_filename,
                subject="Generated Report",
                keywords="report, pdf, psodo",
            )

        doc.build(story, onFirstPage=metadata, onLaterPages=metadata)

        storage: StorageProvider = get_storage()

        pdf_buffer.seek(0)
        check_file_sanity(pdf_buffer, f"{base_filename}.pdf")

        if file_type == "pdf":
            pdf_buffer.seek(0)

            if report.pdf_filepath:
                return storage.replace_file(
                    org_id=user.organisation_id,
                    user_id=user_id,
                    file_type="pdf",
                    filename=base_filename,
                    category="reports",
                    file_buffer=pdf_buffer
                )
            
            else:
                return storage.upload_file(
                    org_id=user.organisation_id,
                    user_id=user_id,
                    file_type="pdf",
                    filename=base_filename,
                    category="reports",
                    file_buffer=pdf_buffer,
                )

        pdf_buffer.seek(0)
        docx_buffer = io.BytesIO()

        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp_pdf:
            tmp_pdf.write(pdf_buffer.read())
            tmp_pdf_path = tmp_pdf.name

        try:
            converter = Converter(tmp_pdf_path)
            converter.convert(docx_buffer)
            converter.close()
        finally:
            os.remove(tmp_pdf_path)

        docx_buffer.seek(0)

        if report.docx_filepath:
            return storage.replace_file(
                org_id=user.organisation_id,
                user_id=user_id,
                file_type="docx",
                filename=base_filename,
                category="reports",
                file_buffer=docx_buffer
            )
        else:
            return storage.upload_file(
                org_id=user.organisation_id,
                user_id=user_id,
                file_type="docx",
                filename=base_filename,
                category="reports",
                file_buffer=docx_buffer,
            )

    finally:
        try:
            response.close()
        except (AttributeError, Exception):
            pass  # boto3 StreamingBody handles cleanup differently



def set_pdf_metadata(canvas, author, title, subject, keywords):
    canvas.setAuthor(author)
    canvas.setTitle(title)
    canvas.setSubject(subject)
    canvas.setKeywords(keywords)


def _register_fonts():
    if not FONT_DIR.exists():
        raise RuntimeError(f"Font directory not found: {FONT_DIR}")

    pdfmetrics.registerFont(TTFont("NotoSans", FONT_DIR / "NotoSans-Regular.ttf"))
    pdfmetrics.registerFont(TTFont("NotoSans-Bold", FONT_DIR / "NotoSans-Bold.ttf"))
    pdfmetrics.registerFont(TTFont("NotoSans-Italic", FONT_DIR / "NotoSans-Italic.ttf"))
    pdfmetrics.registerFont(TTFont("NotoSans-BoldItalic", FONT_DIR / "NotoSans-BoldItalic.ttf"))

    pdfmetrics.registerFontFamily(
        "NotoSans",
        normal="NotoSans",
        bold="NotoSans-Bold",
        italic="NotoSans-Italic",
        boldItalic="NotoSans-BoldItalic",
    )


def create_custom_styles():
    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="CustomHeading1",
        fontSize=16,
        leading=20,
        spaceAfter=12,
        spaceBefore=10,
        alignment=TA_CENTER,
        fontName="NotoSans",
        textColor=colors.black,
    ))

    styles.add(ParagraphStyle(
        name="CustomHeading2",
        fontSize=14,
        leading=18,
        spaceAfter=10,
        spaceBefore=8,
        fontName="NotoSans",
        textColor=colors.black,
    ))

    styles.add(ParagraphStyle(
        name="CustomHeading3",
        fontSize=12,
        leading=16,
        spaceAfter=8,
        spaceBefore=6,
        fontName="NotoSans",
        textColor=colors.black,
    ))

    styles.add(ParagraphStyle(
        name="BodyTextCustom",
        fontSize=10,
        leading=14,
        spaceAfter=6,
        fontName="NotoSans",
        textColor=colors.black,
    ))

    styles.add(ParagraphStyle(
        name="BlockQuoteCustom",
        fontSize=10,
        leading=14,
        leftIndent=20,
        spaceAfter=6,
        fontName="NotoSans",
        textColor=colors.black,
    ))

    styles.add(ParagraphStyle(
        name="BulletCustom",
        fontSize=10,
        leading=14,
        leftIndent=15,
        bulletIndent=5,
        spaceAfter=2,
        fontName="NotoSans",
        textColor=colors.black,
    ))

    styles.add(ParagraphStyle(
        name="MiniHeading",
        fontSize=11,
        leading=14,
        spaceAfter=4,
        fontName="NotoSans",
        textColor=colors.black,
    ))

    return styles


def parse_markdown_to_story(
    lines,
    styles,
    page_break_config: PageBreakConfig | None = None,
):
    story = []
    page_break_config = page_break_config or PageBreakConfig()

    for raw_line in lines:
        line = raw_line.rstrip("\n")

        if line.strip() == page_break_config.explicit_marker:
            story.append(PageBreak())
            continue

        heading = is_heading(line)
        if heading:
            level, text = heading
            text_upper = text.upper()

            if (
                page_break_config.break_before_headings
                and text_upper in page_break_config.break_before_headings
            ):
                story.append(PageBreak())

            if (
                page_break_config.break_before_heading_levels
                and level in page_break_config.break_before_heading_levels
            ):
                story.append(PageBreak())

            style_map = {1: "CustomHeading1", 2: "CustomHeading2"}
            style_name = style_map.get(level, "CustomHeading3")

            processed = apply_inline_styles(text)
            story.append(Paragraph(f"<b>{processed}</b>", styles[style_name]))
            continue

        if is_horizontal_rule(line):
            story.extend([
                Spacer(1, 6),
                HRFlowable(
                    width="100%",
                    thickness=1.25,
                    color=colors.black,
                    spaceBefore=6,
                    spaceAfter=6,
                )
,
                Spacer(1, 6),
            ])
            continue

        if is_blockquote(line):
            inner = apply_inline_styles(line[1:].strip())
            story.append(Paragraph(f"<i>{inner}</i>", styles["BlockQuoteCustom"]))
            continue

        if is_bullet_point(line):
            bullet_text = apply_inline_styles(line.strip()[2:])
            story.append(Paragraph(bullet_text, styles["BulletCustom"], bulletText="•"))
            continue

        if is_mini_heading(line):
            story.append(Paragraph(apply_inline_styles(line), styles["MiniHeading"]))
            continue

        if not line.strip():
            story.append(Spacer(1, 6))
            continue

        story.append(Paragraph(apply_inline_styles(line), styles["BodyTextCustom"]))

    return story


def is_heading(line):
    match = re.match(r"^(#{1,6})\s*(.+)$", line)
    if match:
        return len(match.group(1)), match.group(2).strip()
    return None


def is_horizontal_rule(line):
    return bool(re.match(r"^---+$", line.strip()))


def is_blockquote(line):
    return line.startswith(">")


def is_bullet_point(line):
    return bool(re.match(r"^(\s*)([-•])\s+", line))


def is_mini_heading(line):
    return bool(re.match(r"^\*\*.+?:\*\*", line.strip()))


def apply_inline_styles(text: str) -> str:
    if not text:
        return text

    text = re.sub(r"\*\*\*(.+?)\*\*\*", r"<b><i>\1</i></b>", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(
        r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)",
        r"<i>\1</i>",
        text,
    )

    return text
