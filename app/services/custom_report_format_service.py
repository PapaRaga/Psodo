# app/services/custom_report_format_service.py
from app.services.services_imports import *
from typing import Any
import json
import logging
from app.services.audit_service import log_audit

logger = logging.getLogger(__name__)

def humanize_label(key: str) -> str:
    return key.replace("_", " ").title()

def create_custom_report_format(
    db: Session,
    format: CustomReportFormatCreate,
    endpoint: str,
    action: str,
    detail: str,
) -> CustomReportFormat:

    logger.debug("Starting CustomReportFormat creation")
    logger.debug(f"title={format.title}")
    logger.debug(f"createdby_id={format.createdby_id}")

    creator = (
        db.query(User)
        .filter(User.user_id == format.createdby_id)
        .first()
    )

    if not creator:
        raise HTTPException(
            status_code=NOT_FOUND,
            detail="Creating user not found"
        )

    try:
        cover_page_info = json.loads(format.cover_page_info)
        sections = json.loads(format.sections)
    except Exception:
        logger.exception("Failed to parse cover_page_info or sections JSON")
        raise HTTPException(
            status_code=BAD_REQUEST,
            detail="Invalid JSON for cover_page_info or sections"
        )

    empty_payload: dict[str, Any] = {
        "cover_page": {},
        "sections": {}
    }

    for field in cover_page_info:
        if "key" in field:
            empty_payload["cover_page"][field["key"]] = ""

    for section in sections:
        if "id" in section:
            empty_payload["sections"][section["id"]] = ""

    template_lines: list[str] = []

    template_lines.append(f"# {format.title}")
    template_lines.append("")
    template_lines.append(
        "**Disclaimer:** This report was created with the assistance of Artificial Intelligence."
    )
    template_lines.append("")
    template_lines.append("---")
    template_lines.append("")


    for field in cover_page_info:
        key = field.get("key")
        label = field.get("label") or humanize_label(key)
        if key:
            template_lines.append(
                f"- **{label}:** {{{{ cover_page.{key} }}}}"
            )

    template_lines.append("")
    template_lines.append("---")
    template_lines.append("")

    for section in sections:
        section_id = section.get("id")
        title = section.get("title", section_id)

        if not section_id:
            continue

        template_lines.append(f"## {title}")
        template_lines.append(f"{{{{ sections.{section_id} }}}}")
        template_lines.append("")
        template_lines.append("---")
        template_lines.append("")


    template = "\n".join(template_lines)

    logger.info(f"Generated Payload for Report Format '{format.title}':")
    logger.info(json.dumps(empty_payload, indent=2))
    
    logger.info(f"Generated Template for Report Format '{format.title}':")
    logger.info(f"\n{template}")

    organisation_id = format.organisation_id

    new_format = CustomReportFormat(
        title=format.title,
        description=format.description,
        cover_page_info=json.dumps(cover_page_info),
        sections=json.dumps(sections),
        empty_payload=json.dumps(empty_payload),
        template=template,
        createdby_id=format.createdby_id,
        organisation_id=organisation_id,
        user_group_id=format.user_group_id,
        default=format.default
    )

    db.add(new_format)
    db.commit()
    db.refresh(new_format)

    log_audit(
        db,
        log_type="user",
        action=action,
        detail=detail,
        endpoint=endpoint,
        actor_user_id=creator.user_id,
        actor_name=f"{creator.fname} {creator.lname}",
        item_id=new_format.custom_format_id,
        item_name=new_format.title,
    )

    return new_format

def get_custom_report_format_by_id(
    db: Session,
    custom_format_id: UUID,
    endpoint: str,
    action: str,
    detail: str,
    user: User
) -> CustomReportFormat:

    custom_report_format = (
        db.query(CustomReportFormat)
        .filter(CustomReportFormat.custom_format_id == custom_format_id)
        .first()
    )

    if not custom_report_format:
        raise HTTPException(
            status_code=NOT_FOUND,
            detail="Custom Report Format not found."
        )
    
    if custom_report_format.organisation_id or custom_report_format.user_group_id:
        raise HTTPException(
            status_code=FORBIDDEN,
            detail="Only user-owned custom report formats can be modified."
        )

    log_audit(
        db,
        log_type="user",
        action=action,
        detail=detail,
        endpoint=endpoint,
        actor_user_id=user.user_id,
        actor_name=f"{user.fname} {user.lname}",
        item_id=custom_report_format.custom_format_id,
        item_name=custom_report_format.title,
    )

    return custom_report_format
