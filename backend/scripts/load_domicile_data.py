"""
Script to load Domicile Certificate sample data into MongoDB.

Usage:
    python backend/scripts/load_domicile_data.py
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
from schemas.mongodb_schemas import DomicileDocument


# Domicile Certificate sample data
DOMICILE_DATA = [
    {
        "_id": "domicile_002",
        "certificate_number": "DOMMH00223",
        "name": "Amit Verma",
        "state": "Maharashtra",
        "district": "Thane",
        "issue_date": "2019-03-15",
        "valid_till": "2029-03-14"
    },
    {
        "_id": "domicile_003",
        "certificate_number": "DOMMH00323",
        "name": "Neha Singh",
        "state": "Maharashtra",
        "district": "Mumbai",
        "issue_date": "2021-07-20",
        "valid_till": "2031-07-19"
    },
    {
        "_id": "domicile_004",
        "certificate_number": "DOMGJ00423",
        "name": "Rahul Patel",
        "state": "Gujarat",
        "district": "Surat",
        "issue_date": "2018-11-05",
        "valid_till": "2028-11-04"
    },
    {
        "_id": "domicile_005",
        "certificate_number": "DOMKL00523",
        "name": "Priya Nair",
        "state": "Kerala",
        "district": "Ernakulam",
        "issue_date": "2020-01-12",
        "valid_till": "2030-01-11"
    },
    {
        "_id": "domicile_006",
        "certificate_number": "DOMTN00623",
        "name": "Suresh Kumar",
        "state": "Tamil Nadu",
        "district": "Chennai",
        "issue_date": "2017-09-09",
        "valid_till": "2027-09-08"
    },
    {
        "_id": "domicile_007",
        "certificate_number": "DOMUP00723",
        "name": "Anjali Gupta",
        "state": "Uttar Pradesh",
        "district": "Kanpur Nagar",
        "issue_date": "2022-04-01",
        "valid_till": "2032-03-31"
    },
    {
        "_id": "domicile_008",
        "certificate_number": "DOMGJ00823",
        "name": "Vikram Desai",
        "state": "Gujarat",
        "district": "Ahmedabad",
        "issue_date": "2019-12-18",
        "valid_till": "2029-12-17"
    },
    {
        "_id": "domicile_009",
        "certificate_number": "DOMKA00923",
        "name": "Meera Iyer",
        "state": "Karnataka",
        "district": "Bangalore Urban",
        "issue_date": "2021-06-25",
        "valid_till": "2031-06-24"
    },
    {
        "_id": "domicile_010",
        "certificate_number": "DOMUP01023",
        "name": "Rohit Yadav",
        "state": "Uttar Pradesh",
        "district": "Gautam Buddha Nagar",
        "issue_date": "2018-02-10",
        "valid_till": "2028-02-09"
    },
    {
        "_id": "domicile_011",
        "certificate_number": "DOMUK01123",
        "name": "Kavita Joshi",
        "state": "Uttarakhand",
        "district": "Dehradun",
        "issue_date": "2016-08-30",
        "valid_till": "2026-08-29"
    }
]


def load_domicile_data():
    """Load Domicile Certificate data into MongoDB."""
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
        collection = mongo_service.collection("domicile_db")
        
        # Validate and insert data
        inserted_count = 0
        failed_count = 0
        
        print("📝 Inserting Domicile Certificate records...\n")
        
        for record in DOMICILE_DATA:
            try:
                # Validate against schema
                domicile_doc = DomicileDocument(**record)
                
                # Insert into MongoDB
                result = collection.insert_one(domicile_doc.to_mongo())
                inserted_count += 1
                print(f"✓ Inserted: {record['name']} (Cert: {record['certificate_number']}) - {record['state']}")
                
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
    success = load_domicile_data()
    sys.exit(0 if success else 1)
