import os
import sys
from dataclasses import dataclass
from dotenv import load_dotenv
from typing import Optional

# Assuming you have a CustomException defined elsewhere (e.g., src.utils.exception)
# If not, we'll use a built-in ValueError for immediate configuration checks.
class ConfigurationError(ValueError):
    """Custom exception for configuration errors."""
    pass

# 1. Load Environment Variables from .env file
# This must be the first thing done before attempting to access os.getenv()
load_dotenv() 

# =================================================================================
# --- 1. AWS S3 and External Credentials (Read and Validate) ---
# =================================================================================

# Define a function to safely get environment variables and enforce required ones
def _get_required_env(key: str) -> str:
    """Gets an environment variable or raises a ConfigurationError if missing."""
    value = os.getenv(key)
    if not value:
        raise ConfigurationError(f"CRITICAL: Environment variable '{key}' is required but not set.")
    return value

try:
    # AWS S3 Configuration (Required for MLOps deployment)
    AWS_ACCESS_KEY_ID = _get_required_env("AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY = _get_required_env("AWS_SECRET_ACCESS_KEY")
    AWS_REGION = _get_required_env("AWS_REGION")
    S3_BUCKET_NAME = _get_required_env("S3_BUCKET_NAME")
    MODEL_S3_KEY: Optional[str] = os.getenv("MODEL_S3_KEY", "model.pkl") # Optional with default

    # MongoDB Configuration (Required for Data Ingestion)
    MONGO_DB_URL = _get_required_env("MONGO_DB_URL")
    MONGO_DATABASE = _get_required_env("MONGO_DATABASE")
    MONGO_COLLECTION = _get_required_env("MONGO_COLLECTION")
except ConfigurationError as e:
    # Halt execution immediately if critical configuration is missing
    print(f"FATAL CONFIGURATION ERROR: {e}", file=sys.stderr)
    # Depending on your CI/CD, you might want to raise here: raise e
    # For a module that is imported, it's safer to let the importer handle the error.
    
# =================================================================================
# --- 2. CONSTANTS FOR STATIC FOLDERS (Base directories for artifact storage) ---
# =================================================================================

INGESTION_DIR = "data_ingestion_artifact"
TRANSFORMATION_DIR = "data_transformation_artifact"
MODEL_TRAINER_DIR = "model_trainer_artifact"
# Base directory for all artifacts
ARTIFACTS_BASE_DIR = os.path.join(os.getcwd(), 'artifacts')


# =================================================================================
# --- 3. DATA CLASSES FOR ARTIFACT PATHS ---
# =================================================================================

@dataclass(frozen=True) # Use frozen=True for immutable configuration objects
class DataIngestionConfig:
    """
    Configuration for Data Ingestion component, defining file paths and database connection details.
    """
    # Artifact Paths
    root_dir: str = os.path.join(ARTIFACTS_BASE_DIR, INGESTION_DIR) 
    raw_data_path: str = os.path.join(root_dir, "raw.csv")
    train_data_path: str = os.path.join(root_dir, "train.csv")
    test_data_path: str = os.path.join(root_dir, "test.csv")

    # DB Details (Referencing module-level constants derived from .env)
    db_url: str = MONGO_DB_URL
    db_name: str = MONGO_DATABASE
    collection_name: str = MONGO_COLLECTION


@dataclass(frozen=True)
class DataTransformationConfig:
    """
    Configuration for Data Transformation component, defining paths for preprocessor and arrays.
    """
    root_dir: str = os.path.join(ARTIFACTS_BASE_DIR, TRANSFORMATION_DIR)
    preprocessor_obj_file_path: str = os.path.join(root_dir, "preprocessor.pkl")
    transformed_train_path: str = os.path.join(root_dir, "train.npy")
    transformed_test_path: str = os.path.join(root_dir, "test.npy")


# src/configuration/configuration.py

from dataclasses import dataclass
import os

# Define the artifact directories and filenames relative to the project root
@dataclass
class ModelTrainerConfig:
    """Configuration class for the ModelTrainer component."""
    # Local path where the trained model artifact will be saved
    trained_model_file_path: str = os.path.join("artifacts", "model.pkl") 
    
    # FIX: Defines the attribute that was missing and caused the error
    model_r2_threshold: float = 0.65 
    
    # Placeholder for S3 URI (for completeness in a professional pipeline)
    trained_model_s3_uri: str = "s3://climate-visiblity/model.pkl"
