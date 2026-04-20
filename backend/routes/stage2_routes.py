"""
Stage-2 pipeline API routes.

Handles document upload, PDF parsing, and verification trigger.
"""

from __future__ import annotations

import logging
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, File, HTTPException, UploadFile

from agents import run_stage2_verification
from config import SUPPORTED_FILE_TYPES, TEMP_DIR
from services import PDFParser, PDFParserConfig


logger = logging.getLogger(__name__)


# -----------------------------------------------------------------------------
# Router setup
# -----------------------------------------------------------------------------

router = APIRouter(prefix="/stage2", tags=["stage2"])


# -----------------------------------------------------------------------------
# Validation helpers
# -----------------------------------------------------------------------------


def _safe_filename(filename: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", Path(filename).name)
    return cleaned or "document"


def _validate_extension(upload: UploadFile) -> None:
    extension = Path(upload.filename or "").suffix.lower().lstrip(".")
    if extension not in SUPPORTED_FILE_TYPES:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Unsupported file format '{extension}'. "
                f"Allowed formats: {', '.join(SUPPORTED_FILE_TYPES)}"
            ),
        )


async def _save_upload(upload: UploadFile, target_dir: Path, prefix: str) -> Path:
    _validate_extension(upload)

    target_path = target_dir / f"{prefix}_{_safe_filename(upload.filename or 'document')}"
    target_path.write_bytes(await upload.read())
    await upload.close()

    return target_path


# -----------------------------------------------------------------------------
# Markdown enrichment helpers
# -----------------------------------------------------------------------------


def _append_supporting_documents(markdown_path: Path, supporting_files: List[Path]) -> None:
    if not supporting_files:
        return

    section_lines = ["\n\n---", "## Supporting Documents", ""]
    for file_path in supporting_files:
        section_lines.append(f"- [{file_path.name}]({file_path.name})")

    with markdown_path.open("a", encoding="utf-8") as markdown_file:
        markdown_file.write("\n".join(section_lines) + "\n")


# -----------------------------------------------------------------------------
# Response helpers
# -----------------------------------------------------------------------------


def _build_response_payload(
    stage2_result: Dict[str, Any],
    request_dir: Path,
    markdown_path: Path,
) -> Dict[str, Any]:
    context_file = stage2_result.get("context_file")
    context_sections = _extract_context_sections(context_file)

    final_decision = str(stage2_result.get("final_decision", "") or "").strip()
    if not final_decision:
        final_decision = context_sections.get("Agent 3 Decision", "").strip()

    return {
        "status": "success",
        "request_dir": str(request_dir),
        "markdown_file": str(markdown_path),
        "context_file": context_file,
        "final_decision": final_decision,
        "decision_label": _decision_label(final_decision),
        "context_sections": context_sections,
        "tools_available": stage2_result.get("tools_available", 0),
        "log_file": stage2_result.get("log_file"),
    }


def _decision_label(final_decision: str) -> str:
    text = final_decision.upper()
    if "REJECTED" in text:
        return "REJECTED"
    if "APPROVED" in text:
        return "APPROVED"
    return "REVIEW"


def _extract_context_sections(context_file: Any) -> Dict[str, str]:
    if not context_file:
        return {}

    context_path = Path(str(context_file))
    if not context_path.exists():
        return {}

    text = context_path.read_text(encoding="utf-8")
    sections: Dict[str, str] = {}

    for title in ("Agent 1 Findings", "Agent 2 Findings", "Agent 3 Decision"):
        match = re.search(
            rf"##\s+{re.escape(title)}\s*(.*?)\s*(?:\n##\s+|\Z)",
            text,
            flags=re.DOTALL,
        )
        if match:
            value = match.group(1).strip()
            if value and value != "[Pending]":
                sections[title] = value

    return sections


# -----------------------------------------------------------------------------
# API endpoints
# -----------------------------------------------------------------------------


@router.post("/verify")
async def verify_welfare_application(
    documents: Optional[List[UploadFile]] = File(default=None),
) -> Dict[str, Any]:
    if not documents or len(documents) == 0:
        raise HTTPException(status_code=400, detail="Please upload at least one document")

    request_stamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S_%f")
    request_dir = Path(TEMP_DIR).resolve() / f"request_{request_stamp}"
    request_dir.mkdir(parents=True, exist_ok=True)

    try:
        saved_documents: List[Path] = []
        pdf_document_path: Optional[Path] = None

        for index, document in enumerate(documents, start=1):
            doc_path = await _save_upload(document, request_dir, f"document_{index}")
            saved_documents.append(doc_path)
            
            # Use first PDF or first document for parsing
            if pdf_document_path is None:
                if Path(document.filename or "").suffix.lower() == ".pdf":
                    pdf_document_path = doc_path

        # If no PDF found, use first document for parsing
        if pdf_document_path is None:
            pdf_document_path = saved_documents[0]

        parser = PDFParser(PDFParserConfig(temp_dir=str(request_dir)))
        parse_result = parser.parse_pdf(str(pdf_document_path), doc_name="document")

        if parse_result.get("status") != "success" or not parse_result.get("markdown_file"):
            raise HTTPException(
                status_code=500,
                detail=parse_result.get("error") or "Failed to parse document",
            )

        markdown_path = Path(parse_result["markdown_file"])
        # Append all other documents as supporting documents
        other_docs = [doc for doc in saved_documents if doc != pdf_document_path]
        _append_supporting_documents(markdown_path, other_docs)

        try:
            stage2_result = await run_stage2_verification(
                temp_dir=str(request_dir),
                markdown_file=markdown_path.name,
            )
        except Exception as verification_error:
            logger.error(f"Stage 2 verification failed: {verification_error}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail=f"Verification error: {str(verification_error)}",
            ) from verification_error

        return _build_response_payload(stage2_result, request_dir, markdown_path)
    except HTTPException:
        raise
    except Exception as exc:  # noqa: BLE001
        logger.error(f"Verification endpoint error: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(exc)) from exc
