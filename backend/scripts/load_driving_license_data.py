"""
Script to load Driving License sample data into MongoDB.

Usage:
    python backend/scripts/load_driving_license_data.py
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
from schemas.mongodb_schemas import DrivingLicenseDocument


# Driving License sample data
DRIVING_LICENSE_DATA = [
    {
        "_id": "dl_002",
        "license_number": "MH12-20190022345",
        "name": "Amit Verma",
        "dob": "1992-03-22",
        "address": "Thane, Maharashtra",
        "valid_till": "2032-03-22"
    },
    {
        "_id": "dl_003",
        "license_number": "MH01-20210032345",
        "name": "Neha Singh",
        "dob": "1998-11-10",
        "address": "Mumbai, Maharashtra",
        "valid_till": "2038-11-10"
    },
    {
        "_id": "dl_004",
        "license_number": "GJ05-20180042345",
        "name": "Rahul Patel",
        "dob": "1990-07-05",
        "address": "Surat, Gujarat",
        "valid_till": "2030-07-05"
    },
    {
        "_id": "dl_005",
        "license_number": "KL07-20200052345",
        "name": "Priya Nair",
        "dob": "1996-01-18",
        "address": "Ernakulam, Kerala",
        "valid_till": "2036-01-18"
    },
    {
        "_id": "dl_006",
        "license_number": "TN09-20170062345",
        "name": "Suresh Kumar",
        "dob": "1988-09-12",
        "address": "Chennai, Tamil Nadu",
        "valid_till": "2028-09-12"
    },
    {
        "_id": "dl_007",
        "license_number": "UP78-20220072345",
        "name": "Anjali Gupta",
        "dob": "2000-04-25",
        "address": "Kanpur, Uttar Pradesh",
        "valid_till": "2040-04-25"
    },
    {
        "_id": "dl_008",
        "license_number": "GJ01-20190082345",
        "name": "Vikram Desai",
        "dob": "1993-12-30",
        "address": "Ahmedabad, Gujarat",
        "valid_till": "2033-12-30"
    },
    {
        "_id": "dl_009",
        "license_number": "KA03-20210092345",
        "name": "Meera Iyer",
        "dob": "1997-08-14",
        "address": "Bangalore, Karnataka",
        "valid_till": "2037-08-14"
    },
    {
        "_id": "dl_010",
        "license_number": "UP16-20180010345",
        "name": "Rohit Yadav",
        "dob": "1994-02-02",
        "address": "Noida, Uttar Pradesh",
        "valid_till": "2034-02-02"
    },
    {
        "_id": "dl_011",
        "license_number": "UK07-20160011345",
        "name": "Kavita Joshi",
        "dob": "1985-05-20",
        "address": "Dehradun, Uttarakhand",
        "valid_till": "2026-05-20"
    }
]


def load_driving_license_data():
    """Load Driving License data into MongoDB."""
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
        collection = mongo_service.collection("driving_license_db")
        
        # Validate and insert data
        inserted_count = 0
        failed_count = 0
        
        print("📝 Inserting Driving License records...\n")
        
        for record in DRIVING_LICENSE_DATA:
            try:
                # Validate against schema
                dl_doc = DrivingLicenseDocument(**record)
                
                # Insert into MongoDB
                result = collection.insert_one(dl_doc.to_mongo())
                inserted_count += 1
                print(f"✓ Inserted: {record['name']} (DL: {record['license_number']}) - Valid till: {record['valid_till']}")
                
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
    success = load_driving_license_data()
    sys.exit(0 if success else 1)
