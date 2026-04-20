"""
Script to load Ration Card sample data into MongoDB.

Usage:
    python backend/scripts/load_ration_card_data.py
"""

import sys
import os
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()

# Add backend to path
backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))

from services.mongodb_service import MongoService
from schemas.mongodb_schemas import RationCardDocument


# Ration Card sample data
RATION_CARD_DATA = [
    {
        "_id": "ration_002",
        "ration_card_number": "MH223456789",
        "head_of_family": "Amit Verma",
        "family_members": [
            { "name": "Amit Verma", "age": 33, "relation": "self" },
            { "name": "Pooja Verma", "age": 30, "relation": "spouse" },
            { "name": "Riya Verma", "age": 6, "relation": "daughter" }
        ],
        "category": "APL",
        "address": {
            "district": "Thane",
            "state": "Maharashtra"
        }
    },
    {
        "_id": "ration_003",
        "ration_card_number": "MH323456789",
        "head_of_family": "Neha Singh",
        "family_members": [
            { "name": "Neha Singh", "age": 26, "relation": "self" },
            { "name": "Amit Singh", "age": 29, "relation": "spouse" }
        ],
        "category": "BPL",
        "address": {
            "district": "Mumbai",
            "state": "Maharashtra"
        }
    },
    {
        "_id": "ration_004",
        "ration_card_number": "GJ423456789",
        "head_of_family": "Rahul Patel",
        "family_members": [
            { "name": "Rahul Patel", "age": 34, "relation": "self" },
            { "name": "Kiran Patel", "age": 31, "relation": "spouse" },
            { "name": "Jay Patel", "age": 8, "relation": "son" }
        ],
        "category": "APL",
        "address": {
            "district": "Surat",
            "state": "Gujarat"
        }
    },
    {
        "_id": "ration_005",
        "ration_card_number": "KL523456789",
        "head_of_family": "Priya Nair",
        "family_members": [
            { "name": "Priya Nair", "age": 29, "relation": "self" },
            { "name": "Arun Nair", "age": 32, "relation": "spouse" }
        ],
        "category": "BPL",
        "address": {
            "district": "Ernakulam",
            "state": "Kerala"
        }
    },
    {
        "_id": "ration_006",
        "ration_card_number": "TN623456789",
        "head_of_family": "Suresh Kumar",
        "family_members": [
            { "name": "Suresh Kumar", "age": 37, "relation": "self" },
            { "name": "Lakshmi Kumar", "age": 34, "relation": "spouse" },
            { "name": "Karthik Kumar", "age": 10, "relation": "son" }
        ],
        "category": "APL",
        "address": {
            "district": "Chennai",
            "state": "Tamil Nadu"
        }
    },
    {
        "_id": "ration_007",
        "ration_card_number": "UP723456789",
        "head_of_family": "Anjali Gupta",
        "family_members": [
            { "name": "Anjali Gupta", "age": 24, "relation": "self" },
            { "name": "Rohit Gupta", "age": 27, "relation": "spouse" }
        ],
        "category": "BPL",
        "address": {
            "district": "Kanpur Nagar",
            "state": "Uttar Pradesh"
        }
    },
    {
        "_id": "ration_008",
        "ration_card_number": "GJ823456789",
        "head_of_family": "Vikram Desai",
        "family_members": [
            { "name": "Vikram Desai", "age": 31, "relation": "self" },
            { "name": "Sneha Desai", "age": 28, "relation": "spouse" },
            { "name": "Aryan Desai", "age": 4, "relation": "son" }
        ],
        "category": "APL",
        "address": {
            "district": "Ahmedabad",
            "state": "Gujarat"
        }
    },
    {
        "_id": "ration_009",
        "ration_card_number": "KA923456789",
        "head_of_family": "Meera Iyer",
        "family_members": [
            { "name": "Meera Iyer", "age": 27, "relation": "self" },
            { "name": "Ravi Iyer", "age": 30, "relation": "spouse" }
        ],
        "category": "APL",
        "address": {
            "district": "Bangalore Urban",
            "state": "Karnataka"
        }
    },
    {
        "_id": "ration_010",
        "ration_card_number": "UP103456789",
        "head_of_family": "Rohit Yadav",
        "family_members": [
            { "name": "Rohit Yadav", "age": 30, "relation": "self" },
            { "name": "Sunita Yadav", "age": 27, "relation": "spouse" },
            { "name": "Chintu Yadav", "age": 3, "relation": "son" }
        ],
        "category": "BPL",
        "address": {
            "district": "Gautam Buddha Nagar",
            "state": "Uttar Pradesh"
        }
    },
    {
        "_id": "ration_011",
        "ration_card_number": "UK113456789",
        "head_of_family": "Kavita Joshi",
        "family_members": [
            { "name": "Kavita Joshi", "age": 40, "relation": "self" },
            { "name": "Manoj Joshi", "age": 45, "relation": "spouse" }
        ],
        "category": "APL",
        "address": {
            "district": "Dehradun",
            "state": "Uttarakhand"
        }
    }
]


def load_ration_card_data():
    """Load Ration Card data into MongoDB."""
    # MongoDB connection - adjust URI if needed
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
        collection = mongo_service.collection("ration_card_db")
        
        # Validate and insert data
        inserted_count = 0
        failed_count = 0
        
        print("📝 Inserting Ration Card records...\n")
        
        for record in RATION_CARD_DATA:
            try:
                # Validate against schema
                ration_doc = RationCardDocument(**record)
                
                # Insert into MongoDB
                result = collection.insert_one(ration_doc.to_mongo())
                inserted_count += 1
                print(f"✓ Inserted: {record['head_of_family']} (RC: {record['ration_card_number']})")
                
            except ValueError as e:
                failed_count += 1
                print(f"✗ Validation failed for {record.get('head_of_family', 'Unknown')}: {e}")
            except Exception as e:
                failed_count += 1
                print(f"✗ Insert failed for {record.get('head_of_family', 'Unknown')}: {e}")
        
        print(f"\n{'='*50}")
        print(f"📊 Summary:")
        print(f"   ✓ Successfully inserted: {inserted_count}")
        print(f"   ✗ Failed: {failed_count}")
        print(f"   📈 Total records in collection: {collection.count_documents({})}")
        print(f"{'='*50}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    finally:
        mongo_service.close()
        print("\n🔌 MongoDB connection closed")
    
    return failed_count == 0


if __name__ == "__main__":
    success = load_ration_card_data()
    sys.exit(0 if success else 1)
