"""
Script to load PAN (Permanent Account Number) sample data into MongoDB.

Usage:
    python backend/scripts/load_pan_data.py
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
from schemas.mongodb_schemas import PanDocument


# PAN sample data
PAN_DATA = [
    {
        "_id": "pan_002",
        "pan_number": "FGHIJ5678K",
        "name": "Amit Verma",
        "dob": "1992-03-22",
        "father_name": "Ramesh Verma",
        "category": "individual",
        "linked_aadhaar": "567856785678"
    },
    {
        "_id": "pan_003",
        "pan_number": "KLMNO9012P",
        "name": "Neha Singh",
        "dob": "1998-11-10",
        "father_name": "Rajesh Singh",
        "category": "individual",
        "linked_aadhaar": "789078907890"
    },
    {
        "_id": "pan_004",
        "pan_number": "QRSTU3456V",
        "name": "Rahul Patel",
        "dob": "1990-07-05",
        "father_name": "Mahesh Patel",
        "category": "individual",
        "linked_aadhaar": "234523452345"
    },
    {
        "_id": "pan_005",
        "pan_number": "WXYZA6789B",
        "name": "Priya Nair",
        "dob": "1996-01-18",
        "father_name": "Suresh Nair",
        "category": "individual",
        "linked_aadhaar": "345634563456"
    },
    {
        "_id": "pan_006",
        "pan_number": "BCDEF1234G",
        "name": "Suresh Kumar",
        "dob": "1988-09-12",
        "father_name": "Raghav Kumar",
        "category": "individual",
        "linked_aadhaar": "456745674567"
    },
    {
        "_id": "pan_007",
        "pan_number": "HIJKL5678M",
        "name": "Anjali Gupta",
        "dob": "2000-04-25",
        "father_name": "Vinod Gupta",
        "category": "individual",
        "linked_aadhaar": "567856785679"
    },
    {
        "_id": "pan_008",
        "pan_number": "NOPQR9012S",
        "name": "Vikram Desai",
        "dob": "1993-12-30",
        "father_name": "Harish Desai",
        "category": "individual",
        "linked_aadhaar": "678967896789"
    },
    {
        "_id": "pan_009",
        "pan_number": "TUVWX3456Y",
        "name": "Meera Iyer",
        "dob": "1997-08-14",
        "father_name": "Krishnan Iyer",
        "category": "individual",
        "linked_aadhaar": "789078907891"
    },
    {
        "_id": "pan_010",
        "pan_number": "ZABCD6789E",
        "name": "Rohit Yadav",
        "dob": "1994-02-02",
        "father_name": "Shiv Yadav",
        "category": "individual",
        "linked_aadhaar": "890189018901"
    },
    {
        "_id": "pan_011",
        "pan_number": "EFGHI1234J",
        "name": "Kavita Joshi",
        "dob": "1985-05-20",
        "father_name": "Dinesh Joshi",
        "category": "individual",
        "linked_aadhaar": "901290129012"
    }
]


def load_pan_data():
    """Load PAN data into MongoDB."""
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
        collection = mongo_service.collection("pan_db")
        
        # Validate and insert data
        inserted_count = 0
        failed_count = 0
        
        print("📝 Inserting PAN records...\n")
        
        for record in PAN_DATA:
            try:
                # Validate against schema
                pan_doc = PanDocument(**record)
                
                # Insert into MongoDB
                result = collection.insert_one(pan_doc.to_mongo())
                inserted_count += 1
                print(f"✓ Inserted: {record['name']} (PAN: {record['pan_number']})")
                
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
    success = load_pan_data()
    sys.exit(0 if success else 1)
