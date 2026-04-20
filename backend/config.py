"""
Backend Configuration and Requirements

Core configuration for backend services and dependencies.
"""

from __future__ import annotations

import json
import os
import shlex
from pathlib import Path

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv not installed, will use system env vars only

# PDF Parser Configuration
PYMUPDF_MIN_VERSION = "1.20.0"

# Supported document types
SUPPORTED_FILE_TYPES = [
    'pdf',
    'png',
    'jpg',
    'jpeg',
    'gif',
    'bmp',
]

# Government document processing constants
GOV_DOCUMENT_CONFIG = {
    'max_file_size_mb': 50,
    'supported_formats': ['pdf'],
    'languages': ['en', 'hi', 'mr', 'gu'],  # English, Hindi, Marathi, Gujarati
    'extraction_options': {
        'preserve_layout': True,
        'extract_images': True,
        'extract_text': True,
    }
}

# Output format constants
OUTPUT_FORMATS = {
    'MARKDOWN': 'markdown',
    'JSON': 'json',
    'TEXT': 'text',
}


# -----------------------------------------------------------------------------
# Runtime paths
# -----------------------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
TEMP_DIR = os.getenv('TEMP_DIR', str(BASE_DIR / 'temp'))
STAGE2_CONTEXT_FILENAME = os.getenv('STAGE2_CONTEXT_FILENAME', 'context.md')


# -----------------------------------------------------------------------------
# MongoDB configuration
# -----------------------------------------------------------------------------

MONGODB_URI = os.getenv('MONGODB_URL', 'mongodb://localhost:27017')
MONGODB_DATABASE = os.getenv('MONGODB_DATABASE', 'DB')


# -----------------------------------------------------------------------------
# Agent/model configuration
# -----------------------------------------------------------------------------

MISTRAL_TEXT_MODEL = os.getenv('MISTRAL_TEXT_MODEL', 'magistral-medium-2509')
MISTRAL_VLM_MODEL = os.getenv('MISTRAL_VLM_MODEL', 'pixtral-large-2411')
