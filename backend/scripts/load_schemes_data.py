"""
Script to load Welfare Schemes into MongoDB.

Usage:
    python backend/scripts/load_schemes_data.py
"""

import sys
import os
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()

# Add backend to path
backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))

from services.mongodb_service import MongoService
from schemas.mongodb_schemas import (
    SchemeDocument,
    EligibilityRule,
    RequiredDocument,
    DecisionLogic,
)


# Welfare Schemes data
SCHEMES_DATA = [
    {
        "name": "Old Age Pension Scheme",
        "code": "OAPS001",
        "description": "Provides monthly pension to elderly citizens",
        "state": "All",
        "category": "Social Welfare",
        "required_documents": ["aadhaar", "income", "bank", "voter"],
        "eligibility_rules": [
            "age >= 60",
            "annual_income < 300000"
        ]
    },
    {
        "name": "Farmer Support Scheme",
        "code": "FSS002",
        "description": "Financial assistance to small farmers",
        "state": "All",
        "category": "Agriculture",
        "required_documents": ["aadhaar", "land", "income", "bank"],
        "eligibility_rules": [
            "land_type == agricultural",
            "area_in_acres <= 2",
            "annual_income < 500000"
        ]
    },
    {
        "name": "BPL Ration Subsidy",
        "code": "BPL003",
        "description": "Subsidized food grains for BPL families",
        "state": "All",
        "category": "Food Security",
        "required_documents": ["aadhaar", "ration", "income"],
        "eligibility_rules": [
            "ration.category == BPL",
            "annual_income < 300000"
        ]
    },
    {
        "name": "Student Scholarship Scheme",
        "code": "SSS004",
        "description": "Scholarship for students from low-income families",
        "state": "All",
        "category": "Education",
        "required_documents": ["aadhaar", "income", "domicile", "bank"],
        "eligibility_rules": [
            "age < 25",
            "annual_income < 400000"
        ]
    },
    {
        "name": "Housing Assistance Scheme",
        "code": "HAS005",
        "description": "Financial aid for house construction",
        "state": "All",
        "category": "Housing",
        "required_documents": ["aadhaar", "land", "income", "domicile"],
        "eligibility_rules": [
            "land_type == residential",
            "annual_income < 600000"
        ]
    },
    {
        "name": "Unemployment Allowance",
        "code": "UA006",
        "description": "Support for unemployed youth",
        "state": "All",
        "category": "Employment",
        "required_documents": ["aadhaar", "income", "voter", "bank"],
        "eligibility_rules": [
            "age >= 18",
            "annual_income < 250000"
        ]
    },
    {
        "name": "Women Welfare Scheme",
        "code": "WWS007",
        "description": "Financial aid for women empowerment",
        "state": "All",
        "category": "Women Welfare",
        "required_documents": ["aadhaar", "income", "bank", "ration"],
        "eligibility_rules": [
            "gender == female",
            "annual_income < 300000"
        ]
    },
    {
        "name": "Senior Citizen Travel Scheme",
        "code": "SCTS008",
        "description": "Travel benefits for senior citizens",
        "state": "All",
        "category": "Transport",
        "required_documents": ["aadhaar", "voter", "dl"],
        "eligibility_rules": [
            "age >= 60"
        ]
    },
    {
        "name": "Tax Rebate Scheme",
        "code": "TRS009",
        "description": "Tax benefits for low-income individuals",
        "state": "All",
        "category": "Tax",
        "required_documents": ["aadhaar", "pan", "income"],
        "eligibility_rules": [
            "annual_income < 500000"
        ]
    },
    {
        "name": "Disability Support Scheme",
        "code": "DSS010",
        "description": "Financial aid for differently-abled individuals",
        "state": "All",
        "category": "Health",
        "required_documents": ["aadhaar", "income", "bank"],
        "eligibility_rules": [
            "annual_income < 300000"
        ]
    }
]


def parse_eligibility_rule(rule_str: str) -> EligibilityRule:
    """Parse a simple eligibility rule string into an EligibilityRule object.
    
    Examples:
        "age >= 60" -> EligibilityRule(field="age", operator=">=", value=60, description="age >= 60")
        "annual_income < 300000" -> EligibilityRule(field="annual_income", operator="<", value=300000, ...)
    """
    rule_str = rule_str.strip()
    
    # Parse operators
    operators = ["<=", ">=", "==", "!=", "<", ">"]
    field = None
    operator = None
    value = None
    
    for op in operators:
        if op in rule_str:
            parts = rule_str.split(op)
            if len(parts) == 2:
                field = parts[0].strip()
                operator = op
                value_str = parts[1].strip()
                
                # Try to convert to number
                try:
                    value = int(value_str)
                except ValueError:
                    try:
                        value = float(value_str)
                    except ValueError:
                        value = value_str
                break
    
    if not field or not operator or value is None:
        raise ValueError(f"Cannot parse eligibility rule: {rule_str}")
    
    return EligibilityRule(
        field=field,
        operator=operator,
        value=value,
        description=rule_str
    )


def transform_scheme(scheme_data: dict) -> dict:
    """Transform simplified scheme data to proper SchemeDocument format."""
    now = datetime.now()
    
    # Parse eligibility rules
    eligibility_rules = [
        parse_eligibility_rule(rule)
        for rule in scheme_data.get("eligibility_rules", [])
    ]
    
    # Transform required documents
    required_documents = [
        RequiredDocument(type=doc, mandatory=True)
        for doc in scheme_data.get("required_documents", [])
    ]
    
    # Default decision logic
    decision_logic = DecisionLogic(
        approval_strategy="all_rules_met",
        risk_threshold=0.5
    )
    
    return {
        "_id": scheme_data["code"],
        "name": scheme_data["name"],
        "code": scheme_data["code"],
        "description": scheme_data["description"],
        "state": scheme_data["state"],
        "category": scheme_data["category"],
        "eligibility_rules": eligibility_rules,
        "required_documents": required_documents,
        "decision_logic": decision_logic,
        "created_at": now,
        "updated_at": now
    }


def load_schemes_data():
    """Load Welfare Schemes into MongoDB."""
    # MongoDB connection
    mongo_uri = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
    database_name = os.getenv("MONGO_DB", "DB")
    
    print(f"📊 Connecting to MongoDB: {mongo_uri}")
    print(f"📚 Database: {database_name}\n")
    
    # Initialize service
    mongo_service = MongoService(mongo_uri, database_name)
    
    try:
        # Connect to MongoDB
        mongo_service.connect()
        print("✅ Connected to MongoDB\n")
        
        # Get collection
        collection = mongo_service.collection("schemes")
        
        # Validate and insert data
        inserted_count = 0
        failed_count = 0
        
        print("📝 Inserting Welfare Scheme records...\n")
        
        for scheme_data in SCHEMES_DATA:
            try:
                # Transform data
                transformed = transform_scheme(scheme_data)
                
                # Validate against schema
                scheme_doc = SchemeDocument(**transformed)
                
                # Insert into MongoDB
                result = collection.insert_one(scheme_doc.to_mongo())
                inserted_count += 1
                rules_count = len(scheme_data.get("eligibility_rules", []))
                docs_count = len(scheme_data.get("required_documents", []))
                print(f"✓ Inserted: {scheme_data['name']} ({scheme_data['category']}) - Rules: {rules_count}, Docs: {docs_count}")
                
            except ValueError as e:
                failed_count += 1
                print(f"✗ Validation failed for {scheme_data.get('name', 'Unknown')}: {e}")
            except Exception as e:
                failed_count += 1
                print(f"✗ Insert failed for {scheme_data.get('name', 'Unknown')}: {e}")
        
        print(f"\n{'='*50}")
        print(f"📊 Summary:")
        print(f"   ✓ Successfully inserted: {inserted_count}")
        print(f"   ✗ Failed: {failed_count}")
        print(f"   📈 Total schemes in collection: {collection.count_documents({})}")
        print(f"{'='*50}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    finally:
        mongo_service.close()
        print("\n🔌 MongoDB connection closed")
    
    return failed_count == 0


if __name__ == "__main__":
    success = load_schemes_data()
    sys.exit(0 if success else 1)
