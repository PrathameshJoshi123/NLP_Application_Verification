"""
Streamlit frontend for welfare stage-2 verification.
"""

from __future__ import annotations

import os
from typing import Any, Dict, List

import requests
import streamlit as st


# -----------------------------------------------------------------------------
# Frontend configuration
# -----------------------------------------------------------------------------

DEFAULT_STAGE2_API_URL = os.getenv(
    "STAGE2_API_URL",
    "http://localhost:8000/api/stage2/verify",
)
SUPPORTED_UPLOAD_TYPES = ["pdf", "png", "jpg", "jpeg", "gif", "bmp"]


# -----------------------------------------------------------------------------
# Request helpers
# -----------------------------------------------------------------------------


def _as_request_file(field_name: str, upload: Any) -> tuple[str, tuple[str, bytes, str]]:
    content_type = upload.type or "application/octet-stream"
    return (
        field_name,
        (upload.name, upload.getvalue(), content_type),
    )


def _trigger_stage2_pipeline(
    api_url: str,
    documents: List[Any],
) -> Dict[str, Any]:
    multipart_files: List[tuple[str, tuple[str, bytes, str]]] = []

    for document in documents:
        multipart_files.append(
            _as_request_file("documents", document)
        )

    response = requests.post(api_url, files=multipart_files, timeout=300)
    response.raise_for_status()
    return response.json()


def _decision_label(final_decision: str) -> str:
    decision_text = final_decision.upper()
    if "REJECTED" in decision_text:
        return "REJECTED"
    if "APPROVED" in decision_text:
        return "APPROVED"
    return "REVIEW"


# -----------------------------------------------------------------------------
# Streamlit page
# -----------------------------------------------------------------------------


def main() -> None:
    st.set_page_config(page_title="Welfare Verification", layout="centered")

    st.title("Welfare Application Verification")
    st.caption("Upload documents and run stage-2 verification")

    api_url = st.text_input("Backend API URL", value=DEFAULT_STAGE2_API_URL)

    documents = st.file_uploader(
        "Upload Supporting Documents",
        type=SUPPORTED_UPLOAD_TYPES,
        accept_multiple_files=True,
        help="Upload any relevant documents (Aadhaar, PAN, Application, etc.)"
    )

    if not st.button("Run Verification", type="primary"):
        return

    if not documents:
        st.error("Please upload at least one document.")
        return

    with st.spinner("Running parser and verification agents..."):
        try:
            result = _trigger_stage2_pipeline(
                api_url=api_url,
                documents=documents,
            )
        except requests.RequestException as exc:
            st.error(f"Failed to trigger backend pipeline: {exc}")
            return
        except ValueError:
            st.error("Backend response is not valid JSON.")
            return

    final_decision = str(result.get("final_decision", "")).strip()
    label = str(result.get("decision_label") or _decision_label(final_decision)).upper()

    if label == "APPROVED":
        st.success("Application Status: APPROVED")
    elif label == "REJECTED":
        st.error("Application Status: REJECTED")
    else:
        st.warning("Application Status: REVIEW REQUIRED")

    st.subheader("Decision Explanation")
    if final_decision:
        st.markdown(final_decision)
    else:
        st.info("No decision explanation was returned.")

    context_sections = result.get("context_sections") or {}
    if isinstance(context_sections, dict) and context_sections:
        st.subheader("Verification Findings")
        ordered_titles = [
            "Agent 1 Findings",
            "Agent 2 Findings",
            "Agent 3 Decision",
        ]
        for title in ordered_titles:
            value = str(context_sections.get(title, "")).strip()
            if value:
                with st.expander(title, expanded=(title == "Agent 3 Decision")):
                    st.markdown(value)

    st.subheader("Pipeline Output")
    st.json(
        {
            "status": result.get("status"),
            "decision_label": label,
            "markdown_file": result.get("markdown_file"),
            "context_file": result.get("context_file"),
            "tools_available": result.get("tools_available"),
            "request_dir": result.get("request_dir"),
        }
    )


if __name__ == "__main__":
    main()
