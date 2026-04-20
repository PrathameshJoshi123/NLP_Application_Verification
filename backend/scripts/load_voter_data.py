"""
Script to load Voter registration sample data into MongoDB.

Usage:
    python backend/scripts/load_voter_data.py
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
from schemas.mongodb_schemas import VoterDocument


# Voter registration sample data
VOTER_DATA = [
    {
        "_id": "voter_002",
        "voter_id": "MH/223/456/789",
        "name": "Amit Verma",
        "age": 33,
        "gender": "male",
        "address": {
            "district": "Thane",
            "state": "Maharashtra"
        }
    },
    {
        "_id": "voter_003",
        "voter_id": "MH/323/456/789",
        "name": "Neha Singh",
        "age": 26,
        "gender": "female",
        "address": {
            "district": "Mumbai",
            "state": "Maharashtra"
        }
    },
    {
        "_id": "voter_004",
        "voter_id": "GJ/423/456/789",
        "name": "Rahul Patel",
        "age": 34,
        "gender": "male",
        "address": {
            "district": "Surat",
            "state": "Gujarat"
        }
    },
    {
        "_id": "voter_005",
        "voter_id": "KL/523/456/789",
        "name": "Priya Nair",
        "age": 29,
        "gender": "female",
        "address": {
            "district": "Ernakulam",
            "state": "Kerala"
        }
    },
    {
        "_id": "voter_006",
        "voter_id": "TN/623/456/789",
        "name": "Suresh Kumar",
        "age": 37,
        "gender": "male",
        "address": {
            "district": "Chennai",
            "state": "Tamil Nadu"
        }
    },
    {
        "_id": "voter_007",
        "voter_id": "UP/723/456/789",
        "name": "Anjali Gupta",
        "age": 24,
        "gender": "female",
        "address": {
            "district": "Kanpur Nagar",
            "state": "Uttar Pradesh"
        }
    },
    {
        "_id": "voter_008",
        "voter_id": "GJ/823/456/789",
        "name": "Vikram Desai",
        "age": 31,
        "gender": "male",
        "address": {
            "district": "Ahmedabad",
            "state": "Gujarat"
        }
    },
    {
        "_id": "voter_009",
        "voter_id": "KA/923/456/789",
        "name": "Meera Iyer",
        "age": 27,
        "gender": "female",
        "address": {
            "district": "Bangalore Urban",
            "state": "Karnataka"
        }
    },
    {
        "_id": "voter_010",
        "voter_id": "UP/103/456/789",
        "name": "Rohit Yadav",
        "age": 30,
        "gender": "male",
        "address": {
            "district": "Gautam Buddha Nagar",
            "state": "Uttar Pradesh"
        }
    },
    {
        "_id": "voter_011",
        "voter_id": "UK/113/456/789",
        "name": "Kavita Joshi",
        "age": 40,
        "gender": "female",
        "address": {
            "district": "Dehradun",
            "state": "Uttarakhand"
        }
    }
]


def load_voter_data():
    """Load Voter registration data into MongoDB."""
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
        collection = mongo_service.collection("voter_db")
        
        # Validate and insert data
        inserted_count = 0
        failed_count = 0
        
        print("📝 Inserting Voter registration records...\n")
        
        for record in VOTER_DATA:
            try:
                # Validate against schema
                voter_doc = VoterDocument(**record)
                
                # Insert into MongoDB
                result = collection.insert_one(voter_doc.to_mongo())
                inserted_count += 1
                age = record['age']
                print(f"✓ Inserted: {record['name']} (ID: {record['voter_id']}) - Age: {age}")
                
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
    success = load_voter_data()
    sys.exit(0 if success else 1)
