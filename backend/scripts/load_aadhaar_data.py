"""
Script to load Aadhaar sample data into MongoDB.

Usage:
    python backend/scripts/load_aadhaar_data.py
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
from schemas.mongodb_schemas import AadhaarDocument


# Aadhaar sample data
AADHAAR_DATA = [
    {
        "_id": "aadhaar_002",
        "aadhaar_number": "567856785678",
        "name": "Amit Verma",
        "dob": "1992-03-22",
        "gender": "male",
        "address": {
            "house": "45B",
            "street": "Station Road",
            "village": "Kalyan",
            "district": "Thane",
            "state": "Maharashtra",
            "pincode": "421301"
        },
        "mobile": "9123456780",
        "linked_pan": "FGHIJ5678K"
    },
    {
        "_id": "aadhaar_003",
        "aadhaar_number": "789078907890",
        "name": "Neha Singh",
        "dob": "1998-11-10",
        "gender": "female",
        "address": {
            "house": "22C",
            "street": "LBS Marg",
            "village": "Bhandup",
            "district": "Mumbai",
            "state": "Maharashtra",
            "pincode": "400078"
        },
        "mobile": "9012345678",
        "linked_pan": "KLMNO9012P"
    },
    {
        "_id": "aadhaar_004",
        "aadhaar_number": "234523452345",
        "name": "Rahul Patel",
        "dob": "1990-07-05",
        "gender": "male",
        "address": {
            "house": "78D",
            "street": "Ring Road",
            "village": "Surat",
            "district": "Surat",
            "state": "Gujarat",
            "pincode": "395003"
        },
        "mobile": "9988776655",
        "linked_pan": "QRSTU3456V"
    },
    {
        "_id": "aadhaar_005",
        "aadhaar_number": "345634563456",
        "name": "Priya Nair",
        "dob": "1996-01-18",
        "gender": "female",
        "address": {
            "house": "9A",
            "street": "Marine Drive",
            "village": "Kochi",
            "district": "Ernakulam",
            "state": "Kerala",
            "pincode": "682031"
        },
        "mobile": "9090909090",
        "linked_pan": "WXYZA6789B"
    },
    {
        "_id": "aadhaar_006",
        "aadhaar_number": "456745674567",
        "name": "Suresh Kumar",
        "dob": "1988-09-12",
        "gender": "male",
        "address": {
            "house": "101",
            "street": "Anna Salai",
            "village": "Chennai",
            "district": "Chennai",
            "state": "Tamil Nadu",
            "pincode": "600002"
        },
        "mobile": "9345678901",
        "linked_pan": "BCDEF1234G"
    },
    {
        "_id": "aadhaar_007",
        "aadhaar_number": "567856785679",
        "name": "Anjali Gupta",
        "dob": "2000-04-25",
        "gender": "female",
        "address": {
            "house": "56F",
            "street": "Civil Lines",
            "village": "Kanpur",
            "district": "Kanpur Nagar",
            "state": "Uttar Pradesh",
            "pincode": "208001"
        },
        "mobile": "9234567890",
        "linked_pan": "HIJKL5678M"
    },
    {
        "_id": "aadhaar_008",
        "aadhaar_number": "678967896789",
        "name": "Vikram Desai",
        "dob": "1993-12-30",
        "gender": "male",
        "address": {
            "house": "33G",
            "street": "SG Highway",
            "village": "Ahmedabad",
            "district": "Ahmedabad",
            "state": "Gujarat",
            "pincode": "380015"
        },
        "mobile": "9871234560",
        "linked_pan": "NOPQR9012S"
    },
    {
        "_id": "aadhaar_009",
        "aadhaar_number": "789078907891",
        "name": "Meera Iyer",
        "dob": "1997-08-14",
        "gender": "female",
        "address": {
            "house": "88H",
            "street": "Brigade Road",
            "village": "Bangalore",
            "district": "Bangalore Urban",
            "state": "Karnataka",
            "pincode": "560001"
        },
        "mobile": "9123987654",
        "linked_pan": "TUVWX3456Y"
    },
    {
        "_id": "aadhaar_010",
        "aadhaar_number": "890189018901",
        "name": "Rohit Yadav",
        "dob": "1994-02-02",
        "gender": "male",
        "address": {
            "house": "14J",
            "street": "Sector 18",
            "village": "Noida",
            "district": "Gautam Buddha Nagar",
            "state": "Uttar Pradesh",
            "pincode": "201301"
        },
        "mobile": "9988123456",
        "linked_pan": "ZABCD6789E"
    },
    {
        "_id": "aadhaar_011",
        "aadhaar_number": "901290129012",
        "name": "Kavita Joshi",
        "dob": "1985-05-20",
        "gender": "female",
        "address": {
            "house": "77K",
            "street": "Rajpur Road",
            "village": "Dehradun",
            "district": "Dehradun",
            "state": "Uttarakhand",
            "pincode": "248001"
        },
        "mobile": "9812345670",
        "linked_pan": "EFGHI1234J"
    }
]


def load_aadhaar_data():
    """Load Aadhaar data into MongoDB."""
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
        collection = mongo_service.collection("aadhaar_db")
        
        # Validate and insert data
        inserted_count = 0
        failed_count = 0
        
        print("📝 Inserting Aadhaar records...\n")
        
        for record in AADHAAR_DATA:
            try:
                # Validate against schema
                aadhaar_doc = AadhaarDocument(**record)
                
                # Insert into MongoDB
                result = collection.insert_one(aadhaar_doc.to_mongo())
                inserted_count += 1
                print(f"✓ Inserted: {record['name']} (ID: {result.inserted_id})")
                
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
    success = load_aadhaar_data()
    sys.exit(0 if success else 1)
