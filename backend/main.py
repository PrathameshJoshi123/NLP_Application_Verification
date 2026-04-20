"""
Backend runtime entrypoints.

This module provides FastAPI app bootstrap and function-based stage-2 triggers.
"""

from __future__ import annotations

import asyncio
import importlib
from typing import Any, Dict, Optional

from fastapi import FastAPI

from agents import run_stage2_verification
from config import TEMP_DIR
from routes import stage2_router


# -----------------------------------------------------------------------------
# Runtime bootstrap
# -----------------------------------------------------------------------------


def _load_dotenv_if_available() -> None:
	"""Load .env values when python-dotenv is installed."""
	try:
		dotenv_module = importlib.import_module("dotenv")
		dotenv_module.load_dotenv()
	except ModuleNotFoundError:
		# Environment loading remains optional in constrained setups.
		return


_load_dotenv_if_available()


# -----------------------------------------------------------------------------
# API application
# -----------------------------------------------------------------------------

app = FastAPI(
	title="Welfare Verification Backend",
	version="1.0.0",
)

app.include_router(stage2_router, prefix="/api")


# -----------------------------------------------------------------------------
# Stage-2 trigger
# -----------------------------------------------------------------------------

async def trigger_stage2_verification(
	temp_dir: Optional[str] = None,
	markdown_file: Optional[str] = None,
) -> Dict[str, Any]:
	"""Trigger stage-2 verification using the configured backend/temp folder."""
	return await run_stage2_verification(
		temp_dir=temp_dir or TEMP_DIR,
		markdown_file=markdown_file,
	)


def trigger_stage2_verification_sync(
	temp_dir: Optional[str] = None,
	markdown_file: Optional[str] = None,
) -> Dict[str, Any]:
	"""Synchronous helper for environments that do not call async directly."""
	return asyncio.run(
		trigger_stage2_verification(
			temp_dir=temp_dir,
			markdown_file=markdown_file,
		)
	)
