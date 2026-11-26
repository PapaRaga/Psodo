# app/services/generate_report_service.py
import io
import json
import re
import asyncio
from typing import List
from uuid import UUID
from jinja2 import Template

from app.services.generation_status_service import update_generation_progress
from app.services.llm_service import prompt_llm
from app.services.services_imports import *


def validate_payload_structure(payload: dict, template: dict):
    def recurse(p, t, path=""):
        if not isinstance(p, dict) or not isinstance(t, dict):
            return

        for key in t.keys():
            if key not in p:
                raise ValueError(f"Missing key in payload: {path + key}")

            recurse(p[key], t[key], path + key + ".")

    recurse(payload, template)


def flatten_payload(payload: dict, order: list[str]):
    sections = []
    for key in order:
        value = payload.get(key)
        if value:
            sections.append((key, value))
    return sections


async def generate_custom_report(
    report_format: CustomReportFormat,
    textinputs: List[Input],
    user_id: UUID,
    db: Session,
    cancel=None
) -> io.BytesIO:

    TOTAL_PROMPT_TOKENS = 0
    TOTAL_COMPLETION_TOKENS = 0
    TOTAL_TOKENS_USED = 0

    payload = json.loads(report_format.empty_payload)
    empty_payload = json.dumps(payload, indent=2)

    TextInput1 = textinputs[0].content
    TextInput2 = textinputs[1].content if len(textinputs) > 1 else None
    TextInput3 = textinputs[2].content if len(textinputs) > 2 else None

    PROMPT_FOR_PAYLOAD_VALUE = 20
    OTHER_PROMPT_VALUES = 5
    CURRENT_VALUE = 0

    # --- STAGE 1: STRUCTURED EXTRACTION ---
    prompt_for_payload = f"""
    You are a JSON-only generator. Your output must be strictly valid JSON.

    Instructions:
    - Return only the JSON object — no explanations, no introductions, no Markdown formatting.
    - Do not wrap the JSON in code fences.
    - Use the provided JSON template exactly (keys, structure, casing).
    - Fill values based on the textinput. If a value is missing, leave it as an empty string.
    - All values must be strings (even numbers and dates).
    - Write in first person, professional language, using Australian English spelling.
    - Present statements as fact.
    - Ensure template is filled out with a summary of the information in the textinput.
    - Ensure each block in the payload contains as much information as possible.
    - Aim for at least 3 sentences for each section requiring multiple strings of information.

    Textinput1:
    {TextInput1}

    Textinput2:
    {TextInput2}

    Textinput3:
    {TextInput3}

    JSON Payload Template:
    {empty_payload}
    """

    MAX_ATTEMPTS = 2
    generated_payload_obj = None

    for attempt in range(1, MAX_ATTEMPTS + 1):
        if cancel and cancel.is_set():
            raise asyncio.CancelledError

        result = await prompt_llm(prompt_for_payload, cancel)
        
        if cancel and cancel.is_set():
            raise asyncio.CancelledError
            
        raw_payload = result["text"]
        TOTAL_PROMPT_TOKENS += result["prompt_tokens"]
        TOTAL_COMPLETION_TOKENS += result["completion_tokens"]
        TOTAL_TOKENS_USED += result["total_tokens"]
        print(f"[TOKENS] Stage 1 (Payload Extraction): prompt={result['prompt_tokens']} completion={result['completion_tokens']} total={result['total_tokens']}")

        try:
            cleaned = raw_payload.strip()

            if cleaned.lower().startswith("here is"):
                cleaned = "\n".join(cleaned.splitlines()[1:]).strip()

            cleaned = re.sub(
                r"^```(?:json)?\s*|\s*```$",
                "",
                cleaned,
                flags=re.MULTILINE
            ).strip()

            match = re.search(r"\{.*\}", cleaned, re.DOTALL)
            if match:
                cleaned = match.group(0)

            json_payload = json.loads(cleaned)
            validate_payload_structure(json_payload, payload)
            generated_payload_obj = json_payload
            break

        except (json.JSONDecodeError, Exception):
            if attempt == MAX_ATTEMPTS:
                raise ValueError(
                    "LLM did not return valid JSON after 2 attempts."
                )

    CURRENT_VALUE += PROMPT_FOR_PAYLOAD_VALUE
    update_generation_progress(db, user_id, CURRENT_VALUE)

    # --- STAGE 2: ORDERED CONTENT + COVER CONTEXT ---
    ordered_report_content = []

    cover_dict = generated_payload_obj.get("cover_page", {})
    cover_context_lines = []

    for key, value in cover_dict.items():
        formatted_value = (
            str(value).strip()
            if value and str(value).strip()
            else None
        )

        ordered_report_content.append({
            "type": "cover_detail",
            "key": key,
            "label": key.replace("_", " ").title(),
            "content": formatted_value
            or f"({key.replace('_', ' ').title()})"
        })

        if formatted_value:
            cover_context_lines.append(
                f"- {key.replace('_', ' ').title()}: {formatted_value}"
            )

    cover_context = ""
    if cover_context_lines:
        cover_context = (
            "GLOBAL CONTEXT (Cover Page Details — factual and authoritative):\n"
            + "\n".join(cover_context_lines)
        )

    sections_dict = generated_payload_obj.get("sections", {})
    for key, value in sections_dict.items():
        display_title = key.replace("_", " ").title()

        section_text = (
            value.strip()
            if isinstance(value, str) and value.strip()
            else f"No specific information for {display_title.lower()} was identified."
        )

        ordered_report_content.append({
            "type": "section",
            "key": key,
            "label": display_title,
            "content": section_text
        })

    # --- STAGE 3: ITERATIVE REFINEMENT ---
    standard_instructions = f"""
    Instructions for all report sections:
    - Do NOT include introductions, explanations, or meta-text (e.g., "Here is the summary", "Here is the refined draft content").
    - ONLY output what you are asked to output, follow instructions scrictly and precisely.
    - Do NOT include any Headings or Titles in your output. 
    - Do NOT use hearsay (e.g., "the worker said", "reported"). Present statements as factual observations.
    - Always use the provided worker name instead of "patient" or "worker".
    - Use first-person professional clinical language with Australian English spelling.
    - For bullet-point sections: Output ONLY bullet points (•).
    - For narrative sections (e.g., Presentation): Write in full professional paragraphs.
    - Exclude therapy plans or future outcomes unless specifically requested.
    - If Draft Content is missing or "No specific information", provide a concise professional statement to that effect.
    """

    try:
        custom_configs = {
            s.get("id"): s
            for s in json.loads(report_format.sections)
        }
    except Exception:
        custom_configs = {}

    final_payload = {
        "cover_page": {},
        "sections": {}
    }

    for item in ordered_report_content:
        if item["type"] == "cover_detail":
            final_payload["cover_page"][item["key"]] = item["content"]
            continue

        if item["type"] == "section":
            section_id = item["key"]
            user_section_prompt = custom_configs.get(
                section_id, {}
            ).get("prompt", "Summarise professionally.")

            CURRENT_VALUE += OTHER_PROMPT_VALUES
            update_generation_progress(
                db, user_id, min(CURRENT_VALUE, 98)
            )

            if cancel and cancel.is_set():
                raise asyncio.CancelledError

            refinement_prompt = f"""
            {standard_instructions}

            {cover_context}

            TASK: Refine the following draft content.
            SECTION TITLE: {item['label']}
            USER INSTRUCTIONS: {user_section_prompt}

            DRAFT CONTENT TO REFINE:
            {item['content']}
            """

            result = await prompt_llm(refinement_prompt, cancel)

            if cancel and cancel.is_set():
                raise asyncio.CancelledError
                
            refined_content = result["text"]
            TOTAL_PROMPT_TOKENS += result["prompt_tokens"]
            TOTAL_COMPLETION_TOKENS += result["completion_tokens"]
            TOTAL_TOKENS_USED += result["total_tokens"]
            print(f"[TOKENS] Section '{section_id}': prompt={result['prompt_tokens']} completion={result['completion_tokens']} total={result['total_tokens']}")

            final_payload["sections"][section_id] = refined_content.strip()

    # --- STAGE 4: TEMPLATE RENDERING ---
    try:
        template = Template(report_format.template)
        output_text = template.render(**final_payload)
    except Exception as e:
        output_text = f"Rendering Error: {str(e)}"

    markdown_file = io.BytesIO(output_text.encode("utf-8"))
    markdown_file.seek(0)

    update_generation_progress(db, user_id, 100)

    print("\n" + "=" * 80)
    print(f"[TOTAL TOKENS] prompt={TOTAL_PROMPT_TOKENS} completion={TOTAL_COMPLETION_TOKENS} total={TOTAL_TOKENS_USED}")
    print("=" * 80 + "\n")

    return markdown_file
