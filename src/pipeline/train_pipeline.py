import sys
# Make sure your imports point to the correct locations
from src.utils.exception import CustomException
from src.utils.logger import logging

# --- NEW: Import Configuration Classes ---
from src.configuration.configuration import (
    DataIngestionConfig,
    DataTransformationConfig,
    ModelTrainerConfig
)

# Import the main classes from each component
from src.components.data_ingestion import DataIngestion
from src.components.data_transformation import DataTransformation
from src.components.model_training import ModelTrainer


def run_training_pipeline():
    """
    Orchestrates the execution of the entire training pipeline: 
    Ingestion -> Transformation -> Model Training.
    The specific artifact paths (not just the directory) are passed 
    as the input to the next step.
    
    NOTE: Components are initialized without 'config' argument to align
    with the current structure of the component __init__ methods.
    """
    try:
        logging.info("=====================================================================")
        logging.info(">>>>>>>>>>>>>>>> STARTING TRAINING PIPELINE EXECUTION <<<<<<<<<<<<<<<<<")
        logging.info("=====================================================================")

        # --------------------------------------------------------------------
        # 1. DATA INGESTION COMPONENT
        # --------------------------------------------------------------------
        logging.info("Starting Data Ingestion...")
        
        # Instantiate Component (Configuration handled internally by the component)
        data_ingestion = DataIngestion()
        
        # Initiate and capture the artifact paths (train_path, test_path, and discards the root_dir)
        # FIX: Added third variable to correctly unpack the return value from initiate_data_ingestion
        train_data_path, test_data_path, _ = data_ingestion.initiate_data_ingestion() 
        
        logging.info(f"Data Ingestion complete. Train Path: {train_data_path}, Test Path: {test_data_path}")
        logging.info("-" * 50)
        
        # --------------------------------------------------------------------
        # 2. DATA TRANSFORMATION COMPONENT
        # --------------------------------------------------------------------
        logging.info("Starting Data Transformation...")
        
        # Instantiate Component (Configuration handled internally by the component)
        data_transformation = DataTransformation()
        
        # Pass the specific train/test data paths from Ingestion to Transformation
        # FIX: Added fourth variable (_) to correctly unpack the return value from initiate_data_transformation
        transformed_train_path, transformed_test_path, preprocessor_path, _ = \
            data_transformation.initiate_data_transformation(
                train_path=train_data_path, # Path to train.csv
                test_path=test_data_path    # Path to test.csv
            )

        logging.info(f"Data Transformation complete. Preprocessor saved to: {preprocessor_path}")
        logging.info("-" * 50)

        # --------------------------------------------------------------------
        # 3. MODEL TRAINER COMPONENT
        # --------------------------------------------------------------------
        logging.info("Starting Model Training and Selection...")
        
        # Instantiate Configuration object for the Model Trainer
        model_trainer_config = ModelTrainerConfig()
        
        # Instantiate Component, passing the required 'config' argument
        # FIX: Passing the config object to ModelTrainer() constructor
        model_trainer = ModelTrainer(config=model_trainer_config) 
        
        # Pass the transformed arrays and preprocessor to the Model Trainer
        # FIX: Passing arguments positionally to avoid keyword mismatch error.
        final_model_s3_uri = model_trainer.initiate_model_training(
            transformed_train_path,  # Positional argument 1 (train_path)
            transformed_test_path,   # Positional argument 2 (test_path)
            preprocessor_path        # Positional argument 3 (preprocessor_path)
        )

        logging.info(f"Model Training SUCCESSFUL. Final Model Artifact Status: {final_model_s3_uri}")
        logging.info("=====================================================================")
        logging.info(">>>>>>>>>>>>>>>> TRAINING PIPELINE EXECUTION SUCCESSFUL <<<<<<<<<<<<<<<")
        logging.info("=====================================================================")

        return final_model_s3_uri
    
    except Exception as e:
        # Catch any pipeline-level error and log it
        logging.error(f"FATAL ERROR: Training Pipeline execution failed. Error: {e}")
        raise CustomException(e, sys)


# Main execution block
if __name__ == "__main__":
    run_training_pipeline()
