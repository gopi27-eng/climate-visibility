import os
import sys
import pandas as pd
from sklearn.model_selection import train_test_split

from src.utils.exception import CustomException 
from src.utils.logger import logging

# =================================================================================
# Placeholder for DataIngestionConfig (REPLACE with your actual import)
class DataIngestionConfig:
    root_dir: str = os.path.join(os.getcwd(), 'artifacts', "data_ingestion_artifact") 
    raw_data_path: str = os.path.join(root_dir, "raw.csv")
    train_data_path: str = os.path.join(root_dir, "train.csv")
    test_data_path: str = os.path.join(root_dir, "test.csv")
    DB_NAME: str = "climate_visiblity" 
    COLLECTION_NAME: str = "visiblity"
# =================================================================================

class DataIngestion:
    """
    Component responsible for ingesting and splitting the raw data from a source (e.g., MongoDB).
    """
    def __init__(self):
        logging.info("Initializing Data Ingestion component.")
        self.ingestion_config = DataIngestionConfig()

    def initiate_data_ingestion(self):
        """
        Connects to MongoDB, reads data, and splits it into train and test sets,
        saving the output to a static artifact folder.
        """
        try:
            logging.info("Starting data retrieval/read process...")

            # Ensure the static artifact directory exists
            os.makedirs(self.ingestion_config.root_dir, exist_ok=True)
            logging.info(f"Data Ingestion Artifact Directory ensured: {self.ingestion_config.root_dir}")

            # Simulated data retrieval (replace with actual MongoDB logic)
            data = pd.DataFrame({
                'station_id': range(100),
                'temperature': [i * 0.5 for i in range(100)],
                'visibility': [i % 10 + 5 for i in range(100)],
                'target_feature': [i % 2 for i in range(100)]
            })
            logging.info(f"Data successfully loaded. Shape: {data.shape}")

            # Save Raw Data
            data.to_csv(self.ingestion_config.raw_data_path, index=False, header=True)
            logging.info(f"Raw data saved to: {self.ingestion_config.raw_data_path}")

            # Split Data
            train_set, test_set = train_test_split(data, test_size=0.2, random_state=42)

            # Save Train and Test Data
            train_set.to_csv(self.ingestion_config.train_data_path, index=False, header=True)
            test_set.to_csv(self.ingestion_config.test_data_path, index=False, header=True)

            logging.info("Train and test data split and saved successfully.")

            # ✅ Return exactly three values
            return (
                self.ingestion_config.train_data_path,
                self.ingestion_config.test_data_path,
                self.ingestion_config.raw_data_path
            )

        except Exception as e:
            logging.error(f"FATAL ERROR: Data Ingestion failed. Details: {e}")
            raise CustomException(e, sys)

# =================================================================================
# 🚨 EXECUTION ENTRY POINT FIX 🚨
# =================================================================================
if __name__ == "__main__":
    try:
        logging.info("--- Standalone execution started ---")
        data_ingestion = DataIngestion()
        train_path, test_path, raw_path = data_ingestion.initiate_data_ingestion()
        logging.info(f"--- Data Ingestion SUCCESSFUL ---")
        logging.info(f"Train Path: {train_path}")
        logging.info(f"Test Path: {test_path}")
        logging.info(f"Raw Path: {raw_path}")
    except Exception as e:
        logging.error(f"Standalone Data Ingestion failed completely. Check traceback.")
        sys.exit(1)