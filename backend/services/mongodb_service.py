"""
MongoDB service layer for welfare verification backend.

Responsibilities:
- Create and manage PyMongo connection
- Provide focused query helpers used by agent tools
"""

from __future__ import annotations

import importlib
import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


def _load_pymongo() -> tuple[Any, Any]:
    """Load pymongo symbols lazily to keep startup resilient."""
    try:
        pymongo_module = importlib.import_module("pymongo")
        errors_module = importlib.import_module("pymongo.errors")
        return pymongo_module.MongoClient, errors_module.ConnectionFailure
    except ModuleNotFoundError as exc:
        raise ModuleNotFoundError(
            "pymongo is required for MongoService. Install dependencies from backend/requirements.txt"
        ) from exc


class MongoService:
    """Thin service wrapper around PyMongo with schema-aware operations."""

    def __init__(self, mongo_uri: str, database_name: str):
        self.mongo_uri = mongo_uri
        self.database_name = database_name
        self._client: Optional[Any] = None
        self._db: Optional[Any] = None

    # ------------------------------------------------------------------
    # Connection lifecycle
    # ------------------------------------------------------------------

    def connect(self) -> Any:
        """Connect to MongoDB and return active database handle."""
        if self._db is not None:
            return self._db

        mongo_client_cls, connection_failure_cls = _load_pymongo()

        try:
            self._client = mongo_client_cls(self.mongo_uri, serverSelectionTimeoutMS=7000)
            self._client.admin.command("ping")
            self._db = self._client[self.database_name]
            logger.info("Connected to MongoDB database: %s", self.database_name)
            return self._db
        except connection_failure_cls as exc:
            logger.error("MongoDB connection failed: %s", exc)
            raise

    def close(self) -> None:
        """Close MongoDB client if open."""
        if self._client is not None:
            self._client.close()
            self._client = None
            self._db = None

    # ------------------------------------------------------------------
    # Collection helpers
    # ------------------------------------------------------------------

    def collection(self, collection_name: str) -> Any:
        """Return a collection handle."""
        db = self.connect()
        return db[collection_name]

    def ensure_indexes(self) -> None:
        """Create practical indexes for core lookups."""
        schemes = self.collection("schemes")
        schemes.create_index("code", unique=True)
        schemes.create_index("name")

        self.collection("aadhaar_db").create_index("aadhaar_number", unique=True)
        self.collection("pan_db").create_index("pan_number", unique=True)

    # ------------------------------------------------------------------
    # Query operations used by agents
    # ------------------------------------------------------------------

    def find_scheme(self, query: str) -> Optional[Dict[str, Any]]:
        """Find a scheme by name or code (case-insensitive)."""
        schemes = self.collection("schemes")
        return schemes.find_one(
            {
                "$or": [
                    {"name": {"$regex": query, "$options": "i"}},
                    {"code": {"$regex": query, "$options": "i"}},
                ]
            }
        )

    def get_scheme_by_id(self, scheme_id: str) -> Optional[Dict[str, Any]]:
        """Fetch scheme by `_id`."""
        return self.collection("schemes").find_one({"_id": scheme_id})

    def lookup_documents(
        self,
        collection_name: str,
        filters: Dict[str, Any],
        limit: int = 5,
    ) -> List[Dict[str, Any]]:
        """Generic query helper for demo validation collections."""
        records = self.collection(collection_name).find(filters).limit(limit)
        return list(records)

    def list_collection_names(self) -> List[str]:
        """List all collections in current database."""
        return self.connect().list_collection_names()


def create_mongo_service(mongo_uri: str, database_name: str) -> MongoService:
    """Factory helper for creating MongoService."""
    return MongoService(mongo_uri=mongo_uri, database_name=database_name)
