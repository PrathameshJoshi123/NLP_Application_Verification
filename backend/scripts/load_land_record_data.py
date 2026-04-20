"""
Script to load Land Record sample data into MongoDB.

Usage:
    python backend/scripts/load_land_record_data.py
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
from schemas.mongodb_schemas import LandRecordDocument


# Land Record sample data
LAND_RECORD_DATA = [
    {
        "_id": "land_002",
        "owner_name": "Amit Verma",
        "survey_number": "12/3B",
        "area_in_acres": 0.8,
        "land_type": "residential",
        "district": "Thane",
        "state": "Maharashtra"
    },
    {
        "_id": "land_003",
        "owner_name": "Neha Singh",
        "survey_number": "78/1C",
        "area_in_acres": 0.5,
        "land_type": "residential",
        "district": "Mumbai",
        "state": "Maharashtra"
    },
    {
        "_id": "land_004",
        "owner_name": "Rahul Patel",
        "survey_number": "34/2A",
        "area_in_acres": 2.2,
        "land_type": "agricultural",
        "district": "Surat",
        "state": "Gujarat"
    },
    {
        "_id": "land_005",
        "owner_name": "Priya Nair",
        "survey_number": "56/4D",
        "area_in_acres": 1.1,
        "land_type": "agricultural",
        "district": "Ernakulam",
        "state": "Kerala"
    },
    {
        "_id": "land_006",
        "owner_name": "Suresh Kumar",
        "survey_number": "90/5E",
        "area_in_acres": 3.0,
        "land_type": "agricultural",
        "district": "Chennai",
        "state": "Tamil Nadu"
    },
    {
        "_id": "land_007",
        "owner_name": "Anjali Gupta",
        "survey_number": "21/6F",
        "area_in_acres": 0.6,
        "land_type": "residential",
        "district": "Kanpur Nagar",
        "state": "Uttar Pradesh"
    },
    {
        "_id": "land_008",
        "owner_name": "Vikram Desai",
        "survey_number": "67/7G",
        "area_in_acres": 1.8,
        "land_type": "agricultural",
        "district": "Ahmedabad",
        "state": "Gujarat"
    },
    {
        "_id": "land_009",
        "owner_name": "Meera Iyer",
        "survey_number": "89/8H",
        "area_in_acres": 0.9,
        "land_type": "residential",
        "district": "Bangalore Urban",
        "state": "Karnataka"
    },
    {
        "_id": "land_010",
        "owner_name": "Rohit Yadav",
        "survey_number": "11/9J",
        "area_in_acres": 1.3,
        "land_type": "agricultural",
        "district": "Gautam Buddha Nagar",
        "state": "Uttar Pradesh"
    },
    {
        "_id": "land_011",
        "owner_name": "Kavita Joshi",
        "survey_number": "25/10K",
        "area_in_acres": 0.7,
        "land_type": "residential",
        "district": "Dehradun",
        "state": "Uttarakhand"
    }
]


def load_land_record_data():
    """Load Land Record data into MongoDB."""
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
        collection = mongo_service.collection("land_record_db")
        
        # Validate and insert data
        inserted_count = 0
        failed_count = 0
        
        print("📝 Inserting Land Record records...\n")
        
        for record in LAND_RECORD_DATA:
            try:
                # Validate against schema
                land_doc = LandRecordDocument(**record)
                
                # Insert into MongoDB
                result = collection.insert_one(land_doc.to_mongo())
                inserted_count += 1
                area = record['area_in_acres']
                land_type = record['land_type'].capitalize()
                print(f"✓ Inserted: {record['owner_name']} (Survey: {record['survey_number']}) - {land_type} ({area} acres)")
                
            except ValueError as e:
                failed_count += 1
                print(f"✗ Validation failed for {record.get('owner_name', 'Unknown')}: {e}")
            except Exception as e:
                failed_count += 1
                print(f"✗ Insert failed for {record.get('owner_name', 'Unknown')}: {e}")
        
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
    success = load_land_record_data()
    sys.exit(0 if success else 1)
