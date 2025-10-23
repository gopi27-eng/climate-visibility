# src/database/mongodb_ops.py

import os
import sys  
import pymongo
from pymongo.errors import ServerSelectionTimeoutError, ConnectionFailure, PyMongoError
from dotenv import load_dotenv

# Assuming you have CustomException and logging setup in these modules
from src.utils.exception import CustomException
from src.utils.logger import logging

# --- Configuration Setup ---
# Load environment variables from a .env file located in the project root
load_dotenv()

# The connection string is read securely from the .env file
MONGO_DB_URL = os.getenv("MONGO_DB_URL")

class MongoDBOperation:
    """
    A utility class to handle MongoDB operations. It ensures a persistent
    connection is established and provides a method to fetch all data.
    """
    def __init__(self):
        """Initializes the MongoDB client connection."""
        try:
            if not MONGO_DB_URL:
                logging.error("MONGO_DB_URL environment variable is NOT set.")
                raise ValueError("MONGO_DB_URL environment variable is not set. Cannot establish database connection.")
                
            # Initialize the MongoDB client. Added a timeout for robustness.
            self.client = pymongo.MongoClient(MONGO_DB_URL, serverSelectionTimeoutMS=5000) 
            
            # Pings the deployment to confirm a successful connection
            self.client.admin.command('ping')
            logging.info("Successfully connected to MongoDB Atlas.")
            
        except (ServerSelectionTimeoutError, ConnectionFailure) as e:
            # Catching the common errors related to failing to find or connect to the server
            error_message = f"Failed to connect to MongoDB Atlas (Timeout/Connection Error). Check firewall, network, and connection string: {e}"
            logging.error(error_message)
            raise CustomException(error_message, sys)
        except Exception as e:
            # Catch any other unexpected initialization errors
            error_message = f"An unexpected error occurred during MongoDB client initialization: {e}"
            logging.error(error_message)
            raise CustomException(error_message, sys)


    def get_all_records(self, database_name: str, collection_name: str) -> list:
        """
        Retrieves all documents from a specified MongoDB collection.
        This method is required by the Data Ingestion component.

        :param database_name: The name of the database (e.g., 'climate_visiblity').
        :param collection_name: The name of the collection (e.g., 'visiblity').
        :return: A list of dictionaries, where each dictionary is a document.
        """
        try:
            logging.info(f"Attempting to retrieve all records from {database_name}.{collection_name}")
            
            # Access the specified database and collection
            db = self.client[database_name]
            collection = db[collection_name]
            
            # Use collection.find({}) to retrieve ALL documents, then convert the cursor to a list
            data = list(collection.find({}))
            
            if not data:
                logging.warning(f"Collection {collection_name} in {database_name} is empty.")
                
            logging.info(f"Successfully retrieved {len(data)} records from MongoDB.")
            return data
            
        except PyMongoError as e:
            # Catching any general PyMongo operational error
            error_message = f"MongoDB operation failed while fetching records: {e}"
            logging.error(error_message)
            raise CustomException(error_message, sys)
        except Exception as e:
            error_message = f"An unexpected error occurred during data retrieval: {e}"
            logging.error(error_message)
            raise CustomException(error_message, sys)

# --- Execution Block for Testing ---
if __name__ == "__main__":
    # Test block for standalone verification
    
    # Use the names from your Data Ingestion Config for consistency
    TEST_DB_NAME = "climate_visiblity" 
    TEST_COLLECTION_NAME = "visiblity" 
    
    try:
        logging.info("--- Starting Standalone MongoDB Operation Test ---")
        
        mongo_op = MongoDBOperation()
        
        # Test the core method used by Data Ingestion
        records = mongo_op.get_all_records(
            database_name=TEST_DB_NAME,
            collection_name=TEST_COLLECTION_NAME
        )
        
        if records:
            print(f"\n✅ Standalone Test SUCCESS! Retrieved {len(records)} documents.")
            print(f"Sample Document Keys: {list(records[0].keys())}")
        else:
            print("\n⚠️ Standalone Test SUCCESS, but the collection is EMPTY.")

    except CustomException as e:
        print(f"\n❌ MongoDB Operation Test FAILED (Custom Exception). See logs/traceback for details.")
    except Exception as e:
        print(f"\n❌ MongoDB Operation Test FAILED (General Exception): {e}")