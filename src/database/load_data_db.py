# load_data_to_mongo.py

import pandas as pd
import os
import sys
from src.database.mongodb_ops import MongoDBOperation
from src.utils.exception import CustomException
from src.utils.logger import logging

# --- Configuration (MUST MATCH your .env and config files) ---
LOCAL_CSV_PATH = r"C:\sync data\Desktop\climate_visiblity\notebooks\data.csv"
DB_NAME = "climate_visiblity" 
COLLECTION_NAME = "visiblity" 

def load_csv_to_mongodb():
    """
    Reads local CSV and inserts all records into the target MongoDB collection.
    """
    try:
        logging.info("Starting local CSV data ingestion to MongoDB.")

        # 1. Read the CSV file using Pandas
        if not os.path.exists(LOCAL_CSV_PATH):
            raise FileNotFoundError(f"CSV file not found at path: {LOCAL_CSV_PATH}")
            
        df = pd.read_csv(LOCAL_CSV_PATH)
        logging.info(f"Successfully read CSV with {len(df)} records.")
        
        # 2. Convert DataFrame to a list of dictionaries (MongoDB format)
        # Exclude the pandas index from the dictionary conversion
        records = df.to_dict('records') 

        # 3. Initialize MongoDB Client
        mongo_op = MongoDBOperation()
        
        # 4. Access the collection
        db = mongo_op.client[DB_NAME]
        collection = db[COLLECTION_NAME]
        
        # Optional: Clear old data before inserting new data
        logging.info(f"Clearing existing documents from {COLLECTION_NAME}...")
        collection.delete_many({})
        
        # 5. Insert all records
        logging.info(f"Inserting {len(records)} new documents into MongoDB...")
        collection.insert_many(records)
        
        logging.info(f"Data ingestion to MongoDB successful! Inserted {len(records)} records.")
        
    except Exception as e:
        raise CustomException(f"Failed to load data from CSV to MongoDB: {e}", sys)

if __name__ == "__main__":
    try:
        load_csv_to_mongodb()
        print("\n✅ Local CSV Data successfully uploaded to MongoDB Atlas.")
    except CustomException as e:
        print(f"\n❌ Data Upload Failed. Error: {e}")