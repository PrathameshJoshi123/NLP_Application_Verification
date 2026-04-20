"""
Stage-2 welfare verification orchestrator.

Pipeline:
1) Read parsed markdown and identify the likely scheme.
2) Verify linked document images and cross-check records.
3) Make final approve/reject decision with explanation.

The implementation uses:
- deepagents SDK for supervisor + subagent workflow
- Mistral models (text and multimodal)
- Custom database tools (PyMongo) and filesystem tools for document access
"""

from __future__ import annotations

import asyncio
import logging
from pathlib import Path
import re
from typing import Any, Dict, List, Optional

from deepagents import create_deep_agent
from deepagents.backends import CompositeBackend, FilesystemBackend, StateBackend
from langchain_mistralai import ChatMistralAI
import httpx

from config import (
    MISTRAL_TEXT_MODEL,
    STAGE2_CONTEXT_FILENAME,
    TEMP_DIR,
)
from services.db_tools import get_all_tools


logger = logging.getLogger(__name__)


class BackoffChatMistralAI(ChatMistralAI):
    """ChatMistralAI with exponential backoff for HTTP 429 rate limits."""

    max_rate_limit_retries: int = 200
    base_retry_wait_seconds: float = 1.0
    max_retry_wait_seconds: float = 300.0

    def _retry_wait_seconds(self, retry_number: int) -> float:
        wait = self.base_retry_wait_seconds * (2 ** (retry_number - 1))
        return min(wait, self.max_retry_wait_seconds)

    @staticmethod
    def _is_429_error(error: Exception) -> bool:
        return isinstance(error, httpx.HTTPStatusError) and error.response.status_code == 429

    async def ainvoke(self, input, config=None, **kwargs):
        retry_number = 0

        while True:
            try:
                return await super().ainvoke(input, config=config, **kwargs)
            except Exception as error:
                if not self._is_429_error(error):
                    raise

                retry_number += 1
                if retry_number > self.max_rate_limit_retries:
                    logger.error("Rate limit retries exhausted after %s attempts", self.max_rate_limit_retries)
                    raise

                wait_seconds = self._retry_wait_seconds(retry_number)
                logger.warning(
                    "Mistral 429 rate limit in ainvoke. Retry %s/%s after %.1fs",
                    retry_number,
                    self.max_rate_limit_retries,
                    wait_seconds,
                )
                await asyncio.sleep(wait_seconds)

    async def astream(self, input, config=None, **kwargs):
        retry_number = 0

        while True:
            yielded_any_chunk = False

            try:
                async for chunk in super().astream(input, config=config, **kwargs):
                    yielded_any_chunk = True
                    yield chunk
                return
            except Exception as error:
                if not self._is_429_error(error):
                    raise

                if yielded_any_chunk:
                    logger.error("Mistral 429 occurred after stream output started; skipping retry to avoid duplicate chunks")
                    raise

                retry_number += 1
                if retry_number > self.max_rate_limit_retries:
                    logger.error("Rate limit retries exhausted after %s attempts", self.max_rate_limit_retries)
                    raise

                wait_seconds = self._retry_wait_seconds(retry_number)
                logger.warning(
                    "Mistral 429 rate limit in astream. Retry %s/%s after %.1fs",
                    retry_number,
                    self.max_rate_limit_retries,
                    wait_seconds,
                )
                await asyncio.sleep(wait_seconds)


def create_mistral_model(model_name: str, temperature: float = 0) -> ChatMistralAI:
    """Create Mistral model with 429 exponential backoff retry."""
    return BackoffChatMistralAI(
        model=model_name,
        temperature=temperature,
    )


class WelfareVerificationOrchestrator:
    """Coordinates stage-2 agentic verification for parsed applications."""

    # ------------------------------------------------------------------
    # Public entrypoint
    # ------------------------------------------------------------------

    async def run(
        self,
        temp_dir: Optional[str] = None,
        markdown_file: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Run the complete stage-2 workflow with streaming output.

        Args:
            temp_dir: Folder containing parsed markdown + extracted images.
            markdown_file: Optional markdown file path. Auto-detected if omitted.

        Returns:
            Workflow status, context path, and final decision content.
        """
        working_dir = Path(temp_dir or TEMP_DIR).resolve()
        working_dir.mkdir(parents=True, exist_ok=True)

        md_path = self._resolve_markdown_file(working_dir, markdown_file)
        if md_path is None:
            raise FileNotFoundError(f"No markdown file found in {working_dir}")

        context_path = working_dir / STAGE2_CONTEXT_FILENAME
        self._ensure_context_file(context_path, md_path)

        all_tools = self._load_custom_tools()

        backend = CompositeBackend(
            default=FilesystemBackend(root_dir=str(working_dir), virtual_mode=True),
            routes={"/memories/": StateBackend(), "/temp/": FilesystemBackend(root_dir=f"{str(working_dir)}/temp", virtual_mode=True)},
        )

        # Use plain Mistral model instances without custom invoke wrappers.
        text_model = create_mistral_model(MISTRAL_TEXT_MODEL, temperature=0)

        subagents = [
            {
                "name": "scheme-analyzer",
                "description": "Reads parsed application markdown, identifies matching scheme, and records eligibility/doc requirements.",
                "model": text_model,
                "tools": all_tools,
                "system_prompt": (
                    "You are Agent-1 for welfare intake. "
                    "Read only the application markdown file path provided in the user task using read_file. "
                    "Infer likely scheme, then use database tools to validate scheme existence, "
                    "fetch eligibility rules and required documents. "
                    "Do not search for supporting documents in folders. "
                    "Save findings in /context.md under heading '## Agent 1 Findings'."
                ),
            },
            {
                "name": "document-verifier",
                "description": "Verifies extracted facts and cross-checks records with supporting databases and documents.",
                "model": text_model,
                "tools": all_tools,
                "system_prompt": (
                    "You are Agent-2 for document verification. "
                    "Read the application markdown file path provided in the user task and extract all document IDs present in the application itself "
                    "(for example: Aadhaar number, PAN, ration card, certificate numbers, voter ID, bank account/IFSC, license, pension IDs). "
                    "Use only database tools to verify those IDs. "
                    "Do not verify by looking for uploaded files in folders and do not depend on filesystem document presence. "
                    "If an ID is missing in application text, record it as 'Not Provided in application'. "
                    "Save results in /context.md under heading '## Agent 2 Findings'."
                ),
            },
            {
                "name": "decision-agent",
                "description": "Reads context.md and returns final approval decision with explicit reasons.",
                "model": text_model,
                "tools": all_tools,
                "system_prompt": (
                    "You are Agent-3 decision maker. "
                    "Read /context.md and produce final decision: APPROVED or REJECTED, with concise evidence-based explanation and risk note. "
                    "Then update /context.md under '## Agent 3 Decision' with the final decision text, and return the same decision in your final response."
                ),
            },
        ]

        supervisor = create_deep_agent(
            model=text_model,
            backend=backend,
            tools=all_tools,
            subagents=subagents,
            system_prompt=(
                "You orchestrate a strict 3-step welfare verification workflow. "
                "Delegate in this order only: scheme-analyzer -> document-verifier -> decision-agent. "
                "Ensure Agent-1 and Agent-2 save findings to /context.md before moving forward. "
                "Document verification must use document IDs present in the application markdown and database tools only. "
                "Do not ask agents to verify document files from folder listings. "
                "The agents have: "
                "1) Database tools for MongoDB queries (schemes, identity verification), "
                "2) Deep Agents filesystem tools for reading/writing markdown context files."
            ),
            name="welfare-stage2-supervisor",
        )

        user_task = (
            f"Run stage-2 verification for markdown file '/{md_path.name}'. "
            "1) delegate to scheme-analyzer, "
            "2) delegate to document-verifier, "
            "3) delegate to decision-agent, "
            "Use document IDs present in the application markdown and verify through database tools only; do not look for files in folders. "
            "then return the final decision and short summary."
        )

        # Stream agent execution with detailed progress output
        logger.info("=" * 80)
        logger.info("STAGE-2 VERIFICATION WORKFLOW STARTING")
        logger.info("=" * 80)
        
        final_output = ""
        current_source = ""
        
        # Use streaming to see agent execution in real-time
        async for chunk in supervisor.astream(
            {"messages": [{"role": "user", "content": user_task}]},
            stream_mode=["updates", "messages"],
            subgraphs=True,
            version="v2",
        ):
            is_subagent = any(s.startswith("tools:") for s in chunk.get("ns", []))
            source_name = chunk["ns"][0].split(":")[0] if is_subagent and chunk["ns"] else "supervisor"
            
            # Track and display updates (agent steps)
            if chunk["type"] == "updates":
                for node_name, data in chunk["data"].items():
                    if node_name == "model_request":
                        logger.info(f"\n[{source_name}] → Model processing...")
                    elif node_name == "tools":
                        logger.info(f"[{source_name}] → Tool execution...")
                        # Log tool calls from messages
                        for msg in data.get("messages", []):
                            if hasattr(msg, "tool_calls") and msg.tool_calls:
                                for tc in msg.tool_calls:
                                    logger.info(f"  ├─ Tool: {tc.get('name', 'unknown')}")
                            elif hasattr(msg, "name"):
                                logger.info(f"  └─ Result: {msg.name}")
            
            # Track and display messages (LLM output and tool results)
            elif chunk["type"] == "messages":
                token, metadata = chunk["data"]
                
                # Display tool calls with arguments (only AIMessage has tool_call_chunks)
                if hasattr(token, "tool_call_chunks") and token.tool_call_chunks:
                    for tc in token.tool_call_chunks:
                        if tc.get("name"):
                            logger.info(f"[{source_name}] 🔧 Calling: {tc['name']}")
                        if tc.get("args"):
                            args_preview = str(tc.get("args"))[:120]
                            logger.debug(f"    Args: {args_preview}...")
                
                # Display tool results (ToolMessage type)
                elif hasattr(token, "type") and token.type == "tool":
                    content_preview = str(token.content)[:150] if token.content else "(empty)"
                    logger.info(f"[{source_name}] ✓ Tool result [{token.name}]:")
                    logger.info(f"    {content_preview}")
                
                # Display agent thinking/response (AIMessage type with content)
                elif hasattr(token, "type") and token.type == "ai" and token.content:
                    # Check if this is a tool call message (has tool_call_chunks)
                    has_tool_calls = hasattr(token, "tool_call_chunks") and token.tool_call_chunks
                    if not has_tool_calls:
                        if source_name != current_source:
                            logger.info(f"\n[{source_name}] 💭 Response:")
                            current_source = source_name
                        response_text = self._coerce_content_to_text(token.content)
                        if response_text:
                            response_preview = response_text[:200]
                            logger.info(f"    {response_preview}{'...' if len(response_text) > 200 else ''}")
                            final_output += response_text

        logger.info("\n" + "=" * 80)
        logger.info("STAGE-2 VERIFICATION WORKFLOW COMPLETED")
        logger.info("=" * 80)

        decision_from_context = self._extract_agent3_decision_from_context(context_path)
        final_decision = decision_from_context or final_output.strip()

        if not final_decision:
            final_decision = await self._fallback_decision_from_context(text_model, context_path)
            if final_decision:
                self._update_agent3_decision_in_context(context_path, final_decision)

        return {
            "status": "success",
            "markdown_file": str(md_path),
            "context_file": str(context_path),
            "final_decision": final_decision or "",
            "tools_available": len(all_tools),
        }

    # ------------------------------------------------------------------
    # Setup helpers
    # ------------------------------------------------------------------

    def _resolve_markdown_file(self, working_dir: Path, markdown_file: Optional[str]) -> Optional[Path]:
        if markdown_file:
            candidate = Path(markdown_file)
            if not candidate.is_absolute():
                candidate = working_dir / candidate
            return candidate.resolve() if candidate.exists() else None

        markdown_candidates = sorted(
            path
            for path in working_dir.glob("*.md")
            if path.name.lower() != STAGE2_CONTEXT_FILENAME.lower()
        )
        return markdown_candidates[0] if markdown_candidates else None

    def _ensure_context_file(self, context_path: Path, markdown_path: Path) -> None:
        if context_path.exists():
            return

        starter = (
            "# Stage 2 Verification Context\n\n"
            f"Source markdown: {markdown_path.name}\n\n"
            "## Agent 1 Findings\n\n"
            "[Pending]\n\n"
            "## Agent 2 Findings\n\n"
            "[Pending]\n\n"
            "## Agent 3 Decision\n\n"
            "[Pending]\n"
        )
        context_path.write_text(starter, encoding="utf-8")

    # ------------------------------------------------------------------
    # Custom tools
    # ------------------------------------------------------------------

    def _load_custom_tools(self) -> List[Any]:
        """Load custom database tools without wrapping invoke methods."""
        try:
            tools = get_all_tools()
            logger.info(
                f"Loaded {len(tools)} database tools. "
                f"Filesystem tools (read_file, write_file, edit_file, ls, glob, grep) "
                f"automatically available via Deep Agents FilesystemBackend."
            )
            return tools
        except Exception as e:
            logger.error(f"Failed to load custom tools: {e}")
            return []

    # ------------------------------------------------------------------
    # Result helper
    # ------------------------------------------------------------------

    def _coerce_content_to_text(self, content: Any) -> str:
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            parts: List[str] = []
            for block in content:
                if isinstance(block, str):
                    parts.append(block)
                elif isinstance(block, dict):
                    text_value = block.get("text")
                    if isinstance(text_value, str):
                        parts.append(text_value)
            return "".join(parts)
        return ""

    def _extract_agent3_decision_from_context(self, context_path: Path) -> str:
        if not context_path.exists():
            return ""

        context_text = context_path.read_text(encoding="utf-8")
        match = re.search(
            r"## Agent 3 Decision\s*(.*?)\s*(?:\n##\s+|\Z)",
            context_text,
            flags=re.DOTALL,
        )
        if not match:
            return ""

        decision_text = match.group(1).strip()
        if not decision_text or decision_text == "[Pending]":
            return ""
        return decision_text

    def _update_agent3_decision_in_context(self, context_path: Path, decision_text: str) -> None:
        if not context_path.exists() or not decision_text.strip():
            return

        content = context_path.read_text(encoding="utf-8")
        updated = re.sub(
            r"(## Agent 3 Decision\s*)(.*?)(\s*(?:\n##\s+|\Z))",
            lambda m: f"{m.group(1)}\n{decision_text.strip()}\n\n",
            content,
            flags=re.DOTALL,
            count=1,
        )
        context_path.write_text(updated, encoding="utf-8")

    async def _fallback_decision_from_context(self, model: ChatMistralAI, context_path: Path) -> str:
        if not context_path.exists():
            return ""

        context_text = context_path.read_text(encoding="utf-8")
        if not context_text.strip():
            return ""

        prompt = (
            "You are the final decision agent for welfare verification. "
            "Based on the context below, provide only one final decision with short reasons. "
            "Start the first line with either 'APPROVED:' or 'REJECTED:'.\n\n"
            f"{context_text}"
        )

        try:
            result = await model.ainvoke(prompt)
            response_text = self._coerce_content_to_text(getattr(result, "content", ""))
            return response_text.strip()
        except Exception as exc:
            logger.error("Fallback decision generation failed: %s", exc)
            return ""

    def _extract_final_text(self, result: Dict[str, Any]) -> str:
        messages = result.get("messages", []) if isinstance(result, dict) else []
        for message in reversed(messages):
            content = getattr(message, "content", None)
            if isinstance(content, str) and content.strip():
                return content
        return "No final decision text returned."


async def run_stage2_verification(
    temp_dir: Optional[str] = None,
    markdown_file: Optional[str] = None,
) -> Dict[str, Any]:
    """Convenience wrapper for stage-2 verification."""
    orchestrator = WelfareVerificationOrchestrator()
    return await orchestrator.run(
        temp_dir=temp_dir,
        markdown_file=markdown_file,
    )
