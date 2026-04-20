"""
Script to load Pension Scheme sample data into MongoDB.

Usage:
    python backend/scripts/load_pension_data.py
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
from schemas.mongodb_schemas import PensionDocument


# Pension Scheme sample data
PENSION_DATA = [
    {
        "_id": "pension_002",
        "beneficiary_name": "Amit Verma",
        "scheme_name": "Old Age Pension",
        "monthly_pension": 2000,
        "status": "inactive",
        "district": "Thane",
        "state": "Maharashtra"
    },
    {
        "_id": "pension_003",
        "beneficiary_name": "Neha Singh",
        "scheme_name": "Widow Pension",
        "monthly_pension": 1800,
        "status": "active",
        "district": "Mumbai",
        "state": "Maharashtra"
    },
    {
        "_id": "pension_004",
        "beneficiary_name": "Rahul Patel",
        "scheme_name": "Farmer Pension Scheme",
        "monthly_pension": 2500,
        "status": "active",
        "district": "Surat",
        "state": "Gujarat"
    },
    {
        "_id": "pension_005",
        "beneficiary_name": "Priya Nair",
        "scheme_name": "Widow Pension",
        "monthly_pension": 1800,
        "status": "inactive",
        "district": "Ernakulam",
        "state": "Kerala"
    },
    {
        "_id": "pension_006",
        "beneficiary_name": "Suresh Kumar",
        "scheme_name": "Old Age Pension",
        "monthly_pension": 2200,
        "status": "active",
        "district": "Chennai",
        "state": "Tamil Nadu"
    },
    {
        "_id": "pension_007",
        "beneficiary_name": "Anjali Gupta",
        "scheme_name": "Disability Pension",
        "monthly_pension": 2000,
        "status": "active",
        "district": "Kanpur Nagar",
        "state": "Uttar Pradesh"
    },
    {
        "_id": "pension_008",
        "beneficiary_name": "Vikram Desai",
        "scheme_name": "Farmer Pension Scheme",
        "monthly_pension": 2400,
        "status": "inactive",
        "district": "Ahmedabad",
        "state": "Gujarat"
    },
    {
        "_id": "pension_009",
        "beneficiary_name": "Meera Iyer",
        "scheme_name": "Widow Pension",
        "monthly_pension": 1800,
        "status": "active",
        "district": "Bangalore Urban",
        "state": "Karnataka"
    },
    {
        "_id": "pension_010",
        "beneficiary_name": "Rohit Yadav",
        "scheme_name": "Farmer Pension Scheme",
        "monthly_pension": 2300,
        "status": "active",
        "district": "Gautam Buddha Nagar",
        "state": "Uttar Pradesh"
    },
    {
        "_id": "pension_011",
        "beneficiary_name": "Kavita Joshi",
        "scheme_name": "Old Age Pension",
        "monthly_pension": 2000,
        "status": "active",
        "district": "Dehradun",
        "state": "Uttarakhand"
    }
]


def load_pension_data():
    """Load Pension Scheme data into MongoDB."""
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
        collection = mongo_service.collection("pension_db")
        
        # Validate and insert data
        inserted_count = 0
        failed_count = 0
        
        print("📝 Inserting Pension Scheme records...\n")
        
        for record in PENSION_DATA:
            try:
                # Validate against schema
                pension_doc = PensionDocument(**record)
                
                # Insert into MongoDB
                result = collection.insert_one(pension_doc.to_mongo())
                inserted_count += 1
                status_symbol = "✓ Active" if record['status'] == "active" else "⏸ Inactive"
                print(f"✓ Inserted: {record['beneficiary_name']} ({record['scheme_name']}) - ₹{record['monthly_pension']}/month [{status_symbol}]")
                
            except ValueError as e:
                failed_count += 1
                print(f"✗ Validation failed for {record.get('beneficiary_name', 'Unknown')}: {e}")
            except Exception as e:
                failed_count += 1
                print(f"✗ Insert failed for {record.get('beneficiary_name', 'Unknown')}: {e}")
        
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
    success = load_pension_data()
    sys.exit(0 if success else 1)
