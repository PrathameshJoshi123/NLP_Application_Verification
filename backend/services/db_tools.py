"""
Custom database and file system tools for welfare verification agent.

Replaces MongoDB MCP server with direct PyMongo queries and filesystem access.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

from langchain.tools import tool

from .mongodb_service import MongoService

logger = logging.getLogger(__name__)


# Global MongoDB service instance - initialized on first use
_mongo_service: Optional[MongoService] = None


def get_mongo_service(mongo_uri: str, database_name: str) -> MongoService:
    """Get or create global MongoDB service instance."""
    global _mongo_service
    if _mongo_service is None:
        _mongo_service = MongoService(mongo_uri=mongo_uri, database_name=database_name)
        _mongo_service.connect()
    return _mongo_service


# =============================================================================
# MongoDB Query Tools
# =============================================================================


@tool
def find_scheme_by_code(scheme_code: str) -> str:
    """
    Find a scheme by its code in the schemes collection.
    
    Args:
        scheme_code: The scheme code to search for (e.g., "PENSION_SCHEME")
    
    Returns:
        JSON string containing scheme details or error message
    """
    try:
        from config import MONGODB_URI, MONGODB_DATABASE
        mongo = get_mongo_service(MONGODB_URI, MONGODB_DATABASE)
        
        result = mongo.collection("schemes").find_one(
            {"code": {"$regex": f"^{scheme_code}$", "$options": "i"}}
        )
        
        if result:
            result["_id"] = str(result.get("_id", ""))
            return json.dumps({
                "status": "success",
                "scheme": result
            }, default=str)
        else:
            return json.dumps({
                "status": "not_found",
                "message": f"Scheme with code '{scheme_code}' not found"
            })
    except Exception as e:
        logger.error(f"Error finding scheme: {e}")
        return json.dumps({
            "status": "error",
            "message": str(e)
        })


@tool
def find_scheme_by_name(scheme_name: str) -> str:
    """
    Find a scheme by name (fuzzy match).
    
    Args:
        scheme_name: The scheme name to search for
    
    Returns:
        JSON string containing matching schemes
    """
    try:
        from config import MONGODB_URI, MONGODB_DATABASE
        mongo = get_mongo_service(MONGODB_URI, MONGODB_DATABASE)
        
        results = mongo.collection("schemes").find(
            {"name": {"$regex": scheme_name, "$options": "i"}}
        ).limit(5)
        
        schemes = []
        for doc in results:
            doc["_id"] = str(doc.get("_id", ""))
            schemes.append(doc)
        
        return json.dumps({
            "status": "success",
            "count": len(schemes),
            "schemes": schemes
        }, default=str)
    except Exception as e:
        logger.error(f"Error finding scheme by name: {e}")
        return json.dumps({
            "status": "error",
            "message": str(e)
        })


@tool
def get_scheme_eligibility_rules(scheme_code: str) -> str:
    """
    Get eligibility rules for a specific scheme.
    
    Args:
        scheme_code: The scheme code
    
    Returns:
        JSON string containing eligibility rules
    """
    try:
        from config import MONGODB_URI, MONGODB_DATABASE
        mongo = get_mongo_service(MONGODB_URI, MONGODB_DATABASE)
        
        result = mongo.collection("schemes").find_one(
            {"code": {"$regex": f"^{scheme_code}$", "$options": "i"}},
            {"eligibility_rules": 1, "name": 1, "code": 1}
        )
        
        if result:
            return json.dumps({
                "status": "success",
                "scheme_name": result.get("name", ""),
                "scheme_code": result.get("code", ""),
                "eligibility_rules": result.get("eligibility_rules", [])
            }, default=str)
        else:
            return json.dumps({
                "status": "not_found",
                "message": f"Scheme '{scheme_code}' not found"
            })
    except Exception as e:
        logger.error(f"Error fetching eligibility rules: {e}")
        return json.dumps({
            "status": "error",
            "message": str(e)
        })


@tool
def get_scheme_required_documents(scheme_code: str) -> str:
    """
    Get required documents for a specific scheme.
    
    Args:
        scheme_code: The scheme code
    
    Returns:
        JSON string containing required document list
    """
    try:
        from config import MONGODB_URI, MONGODB_DATABASE
        mongo = get_mongo_service(MONGODB_URI, MONGODB_DATABASE)
        
        result = mongo.collection("schemes").find_one(
            {"code": {"$regex": f"^{scheme_code}$", "$options": "i"}},
            {"required_documents": 1, "name": 1}
        )
        
        if result:
            return json.dumps({
                "status": "success",
                "scheme_name": result.get("name", ""),
                "required_documents": result.get("required_documents", [])
            }, default=str)
        else:
            return json.dumps({
                "status": "not_found",
                "message": f"Scheme '{scheme_code}' not found"
            })
    except Exception as e:
        logger.error(f"Error fetching required documents: {e}")
        return json.dumps({
            "status": "error",
            "message": str(e)
        })


@tool
def verify_aadhaar_record(aadhaar_number: str) -> str:
    """
    Look up Aadhaar record from demo database.
    
    Args:
        aadhaar_number: The Aadhaar number to verify
    
    Returns:
        JSON string containing Aadhaar record details
    """
    try:
        from config import MONGODB_URI, MONGODB_DATABASE
        mongo = get_mongo_service(MONGODB_URI, MONGODB_DATABASE)
        
        result = mongo.collection("aadhaar_db").find_one(
            {"aadhaar_number": aadhaar_number}
        )
        
        if result:
            result["_id"] = str(result.get("_id", ""))
            return json.dumps({
                "status": "success",
                "record": result
            }, default=str)
        else:
            return json.dumps({
                "status": "not_found",
                "message": f"Aadhaar record '{aadhaar_number}' not found"
            })
    except Exception as e:
        logger.error(f"Error verifying Aadhaar: {e}")
        return json.dumps({
            "status": "error",
            "message": str(e)
        })


@tool
def verify_pan_record(pan_number: str) -> str:
    """
    Look up PAN record from demo database.
    
    Args:
        pan_number: The PAN number to verify
    
    Returns:
        JSON string containing PAN record details
    """
    try:
        from config import MONGODB_URI, MONGODB_DATABASE
        mongo = get_mongo_service(MONGODB_URI, MONGODB_DATABASE)
        
        result = mongo.collection("pan_db").find_one(
            {"pan_number": pan_number}
        )
        
        if result:
            result["_id"] = str(result.get("_id", ""))
            return json.dumps({
                "status": "success",
                "record": result
            }, default=str)
        else:
            return json.dumps({
                "status": "not_found",
                "message": f"PAN record '{pan_number}' not found"
            })
    except Exception as e:
        logger.error(f"Error verifying PAN: {e}")
        return json.dumps({
            "status": "error",
            "message": str(e)
        })


@tool
def verify_ration_card_record(ration_card_number: str) -> str:
    """
    Look up Ration Card record from demo database.
    
    Args:
        ration_card_number: The Ration Card number to verify
    
    Returns:
        JSON string containing Ration Card record details
    """
    try:
        from config import MONGODB_URI, MONGODB_DATABASE
        mongo = get_mongo_service(MONGODB_URI, MONGODB_DATABASE)
        
        result = mongo.collection("ration_card_db").find_one(
            {"ration_card_number": ration_card_number}
        )
        
        if result:
            result["_id"] = str(result.get("_id", ""))
            return json.dumps({
                "status": "success",
                "record": result
            }, default=str)
        else:
            return json.dumps({
                "status": "not_found",
                "message": f"Ration Card '{ration_card_number}' not found"
            })
    except Exception as e:
        logger.error(f"Error verifying Ration Card: {e}")
        return json.dumps({
            "status": "error",
            "message": str(e)
        })


@tool
def verify_domicile_certificate(certificate_number: str) -> str:
    """
    Look up Domicile Certificate from demo database.
    
    Args:
        certificate_number: The certificate number to verify
    
    Returns:
        JSON string containing certificate details
    """
    try:
        from config import MONGODB_URI, MONGODB_DATABASE
        mongo = get_mongo_service(MONGODB_URI, MONGODB_DATABASE)
        
        result = mongo.collection("domicile_db").find_one(
            {"certificate_number": certificate_number}
        )
        
        if result:
            result["_id"] = str(result.get("_id", ""))
            return json.dumps({
                "status": "success",
                "record": result
            }, default=str)
        else:
            return json.dumps({
                "status": "not_found",
                "message": f"Domicile certificate '{certificate_number}' not found"
            })
    except Exception as e:
        logger.error(f"Error verifying Domicile: {e}")
        return json.dumps({
            "status": "error",
            "message": str(e)
        })


@tool
def verify_income_certificate(certificate_number: str) -> str:
    """
    Look up Income Certificate from demo database.
    
    Args:
        certificate_number: The certificate number to verify
    
    Returns:
        JSON string containing certificate details
    """
    try:
        from config import MONGODB_URI, MONGODB_DATABASE
        mongo = get_mongo_service(MONGODB_URI, MONGODB_DATABASE)
        
        result = mongo.collection("income_db").find_one(
            {"certificate_number": certificate_number}
        )
        
        if result:
            result["_id"] = str(result.get("_id", ""))
            return json.dumps({
                "status": "success",
                "record": result
            }, default=str)
        else:
            return json.dumps({
                "status": "not_found",
                "message": f"Income certificate '{certificate_number}' not found"
            })
    except Exception as e:
        logger.error(f"Error verifying Income Certificate: {e}")
        return json.dumps({
            "status": "error",
            "message": str(e)
        })


@tool
def query_database_generic(
    collection_name: str,
    query: Dict[str, Any] | None = None,
    limit: int = 10
) -> str:
    """
    Generic query tool for any MongoDB collection.
    
    Args:
        collection_name: Name of the collection to query
        query: MongoDB query filter (as JSON dict). If None, returns all documents
        limit: Maximum documents to return
    
    Returns:
        JSON string containing query results
    """
    try:
        from config import MONGODB_URI, MONGODB_DATABASE
        mongo = get_mongo_service(MONGODB_URI, MONGODB_DATABASE)
        
        query_filter = query or {}
        results = mongo.collection(collection_name).find(query_filter).limit(limit)
        
        docs = []
        for doc in results:
            doc["_id"] = str(doc.get("_id", ""))
            docs.append(doc)
        
        return json.dumps({
            "status": "success",
            "collection": collection_name,
            "count": len(docs),
            "documents": docs
        }, default=str)
    except Exception as e:
        logger.error(f"Error in generic query: {e}")
        return json.dumps({
            "status": "error",
            "message": str(e)
        })


@tool
def list_database_collections() -> str:
    """
    List all available collections in the database.
    
    Returns:
        JSON string containing list of collection names
    """
    try:
        from config import MONGODB_URI, MONGODB_DATABASE
        mongo = get_mongo_service(MONGODB_URI, MONGODB_DATABASE)
        
        collections = mongo.list_collection_names()
        
        return json.dumps({
            "status": "success",
            "collections": collections,
            "count": len(collections)
        })
    except Exception as e:
        logger.error(f"Error listing collections: {e}")
        return json.dumps({
            "status": "error",
            "message": str(e)
        })


# =============================================================================
# NOTE: File System Tools
# =============================================================================
# File system operations are provided by Deep Agents' FilesystemBackend:
# - read_file: Read files (supports images as multimodal content blocks)
# - write_file: Write or append to files
# - edit_file: Edit specific lines in files
# - ls: List directory contents
# - glob: Find files matching patterns
# - grep: Search within files
#
# These are automatically available to agents and support images natively.
# No custom file system tools needed.


# =============================================================================
# Tool collection
# =============================================================================


def get_all_tools() -> List[Any]:
    """
    Return all available database tools for the agent.
    
    File system tools are automatically provided by Deep Agents' FilesystemBackend:
    - read_file: Read files (supports images as multimodal content)
    - write_file: Write or append to files
    - edit_file: Edit specific lines in files
    - ls: List directory contents
    - glob: Find files matching patterns
    - grep: Search within files
    
    Returns:
        List of database tools
    """
    return [
        # Database tools
        find_scheme_by_code,
        find_scheme_by_name,
        get_scheme_eligibility_rules,
        get_scheme_required_documents,
        verify_aadhaar_record,
        verify_pan_record,
        verify_ration_card_record,
        verify_domicile_certificate,
        verify_income_certificate,
        query_database_generic,
        list_database_collections,
        # File system tools are automatically provided by Deep Agents FilesystemBackend
    ]
