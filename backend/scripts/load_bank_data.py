"""
Script to load Bank Account sample data into MongoDB.

Usage:
    python backend/scripts/load_bank_data.py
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
from schemas.mongodb_schemas import BankDocument


# Bank Account sample data
BANK_DATA = [
    {
        "_id": "bank_002",
        "account_number": "223456789012",
        "ifsc": "SBIN0002234",
        "name": "Amit Verma",
        "aadhaar_linked": True,
        "bank_name": "State Bank of India",
        "branch": "Thane"
    },
    {
        "_id": "bank_003",
        "account_number": "323456789012",
        "ifsc": "HDFC0001234",
        "name": "Neha Singh",
        "aadhaar_linked": True,
        "bank_name": "HDFC Bank",
        "branch": "Mumbai"
    },
    {
        "_id": "bank_004",
        "account_number": "423456789012",
        "ifsc": "ICIC0001234",
        "name": "Rahul Patel",
        "aadhaar_linked": True,
        "bank_name": "ICICI Bank",
        "branch": "Surat"
    },
    {
        "_id": "bank_005",
        "account_number": "523456789012",
        "ifsc": "SBIN0005234",
        "name": "Priya Nair",
        "aadhaar_linked": True,
        "bank_name": "State Bank of India",
        "branch": "Kochi"
    },
    {
        "_id": "bank_006",
        "account_number": "623456789012",
        "ifsc": "AXIS0001234",
        "name": "Suresh Kumar",
        "aadhaar_linked": True,
        "bank_name": "Axis Bank",
        "branch": "Chennai"
    },
    {
        "_id": "bank_007",
        "account_number": "723456789012",
        "ifsc": "PNB0001234",
        "name": "Anjali Gupta",
        "aadhaar_linked": True,
        "bank_name": "Punjab National Bank",
        "branch": "Kanpur"
    },
    {
        "_id": "bank_008",
        "account_number": "823456789012",
        "ifsc": "ICIC0008234",
        "name": "Vikram Desai",
        "aadhaar_linked": True,
        "bank_name": "ICICI Bank",
        "branch": "Ahmedabad"
    },
    {
        "_id": "bank_009",
        "account_number": "923456789012",
        "ifsc": "HDFC0009234",
        "name": "Meera Iyer",
        "aadhaar_linked": True,
        "bank_name": "HDFC Bank",
        "branch": "Bangalore"
    },
    {
        "_id": "bank_010",
        "account_number": "103456789012",
        "ifsc": "SBIN0010234",
        "name": "Rohit Yadav",
        "aadhaar_linked": True,
        "bank_name": "State Bank of India",
        "branch": "Noida"
    },
    {
        "_id": "bank_011",
        "account_number": "113456789012",
        "ifsc": "UBIN0001234",
        "name": "Kavita Joshi",
        "aadhaar_linked": True,
        "bank_name": "Union Bank of India",
        "branch": "Dehradun"
    }
]


def load_bank_data():
    """Load Bank Account data into MongoDB."""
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
        collection = mongo_service.collection("bank_db")
        
        # Validate and insert data
        inserted_count = 0
        failed_count = 0
        
        print("📝 Inserting Bank Account records...\n")
        
        for record in BANK_DATA:
            try:
                # Validate against schema
                bank_doc = BankDocument(**record)
                
                # Insert into MongoDB
                result = collection.insert_one(bank_doc.to_mongo())
                inserted_count += 1
                aadhaar_status = "🔗 Aadhaar Linked" if record['aadhaar_linked'] else "❌ Not Linked"
                print(f"✓ Inserted: {record['name']} ({record['bank_name']}) - {aadhaar_status}")
                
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
    success = load_bank_data()
    sys.exit(0 if success else 1)
