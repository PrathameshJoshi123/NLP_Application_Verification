"""
Script to load Income Certificate sample data into MongoDB.

Usage:
    python backend/scripts/load_income_data.py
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
from schemas.mongodb_schemas import IncomeDocument


# Income Certificate sample data
INCOME_DATA = [
    {
        "_id": "income_002",
        "certificate_number": "INC223456",
        "name": "Amit Verma",
        "annual_income": 600000,
        "monthly_income": 50000,
        "issued_by": "Tehsildar",
        "issue_date": "2024-12-15"
    },
    {
        "_id": "income_003",
        "certificate_number": "INC323456",
        "name": "Neha Singh",
        "annual_income": 240000,
        "monthly_income": 20000,
        "issued_by": "Tehsildar",
        "issue_date": "2025-02-10"
    },
    {
        "_id": "income_004",
        "certificate_number": "INC423456",
        "name": "Rahul Patel",
        "annual_income": 750000,
        "monthly_income": 62500,
        "issued_by": "Tehsildar",
        "issue_date": "2024-11-05"
    },
    {
        "_id": "income_005",
        "certificate_number": "INC523456",
        "name": "Priya Nair",
        "annual_income": 320000,
        "monthly_income": 26667,
        "issued_by": "Tehsildar",
        "issue_date": "2025-01-20"
    },
    {
        "_id": "income_006",
        "certificate_number": "INC623456",
        "name": "Suresh Kumar",
        "annual_income": 900000,
        "monthly_income": 75000,
        "issued_by": "Tehsildar",
        "issue_date": "2024-10-01"
    },
    {
        "_id": "income_007",
        "certificate_number": "INC723456",
        "name": "Anjali Gupta",
        "annual_income": 180000,
        "monthly_income": 15000,
        "issued_by": "Tehsildar",
        "issue_date": "2025-03-01"
    },
    {
        "_id": "income_008",
        "certificate_number": "INC823456",
        "name": "Vikram Desai",
        "annual_income": 680000,
        "monthly_income": 56667,
        "issued_by": "Tehsildar",
        "issue_date": "2024-09-18"
    },
    {
        "_id": "income_009",
        "certificate_number": "INC923456",
        "name": "Meera Iyer",
        "annual_income": 520000,
        "monthly_income": 43333,
        "issued_by": "Tehsildar",
        "issue_date": "2025-02-25"
    },
    {
        "_id": "income_010",
        "certificate_number": "INC103456",
        "name": "Rohit Yadav",
        "annual_income": 270000,
        "monthly_income": 22500,
        "issued_by": "Tehsildar",
        "issue_date": "2025-01-05"
    },
    {
        "_id": "income_011",
        "certificate_number": "INC113456",
        "name": "Kavita Joshi",
        "annual_income": 450000,
        "monthly_income": 37500,
        "issued_by": "Tehsildar",
        "issue_date": "2024-08-30"
    }
]


def load_income_data():
    """Load Income Certificate data into MongoDB."""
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
        collection = mongo_service.collection("income_db")
        
        # Validate and insert data
        inserted_count = 0
        failed_count = 0
        
        print("📝 Inserting Income Certificate records...\n")
        
        for record in INCOME_DATA:
            try:
                # Validate against schema
                income_doc = IncomeDocument(**record)
                
                # Insert into MongoDB
                result = collection.insert_one(income_doc.to_mongo())
                inserted_count += 1
                annual = record['annual_income']
                print(f"✓ Inserted: {record['name']} (Cert: {record['certificate_number']}) - Annual: ₹{annual:,}")
                
            except ValueError as e:
                failed_count += 1
                print(f"✗ Validation failed for {record.get('name', 'Unknown')}: {e}")
            except Exception as e:
                failed_count += 1
                print(f"✗ Insert failed for {record.get('name', 'Unknown')}: {e}")
        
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
    success = load_income_data()
    sys.exit(0 if success else 1)
