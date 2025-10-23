import boto3
import os
import sys
from typing import Optional
from src.utils.exception import CustomException
from src.utils.logger import logging

# IMPORTANT UPDATE: Importing all constants from the central configuration file
# Note: These constants hold the values read from environment variables.
from src.configuration.configuration import (
    AWS_ACCESS_KEY_ID, 
    AWS_SECRET_ACCESS_KEY, 
    AWS_REGION, 
    S3_BUCKET_NAME
)


def _get_s3_client() -> boto3.client:
    """Initializes and returns a configured Boto3 S3 client."""
    try:
        logging.info(f"Initializing Boto3 S3 client in region: {AWS_REGION}...")
        s3_client = boto3.client(
            's3',
            aws_access_key_id=AWS_ACCESS_KEY_ID,
            aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
            region_name=AWS_REGION
        )
        return s3_client
    except Exception as e:
        error_message = f"Failed to initialize S3 client. Check AWS credentials and region. Error: {e}"
        logging.error(error_message)
        raise CustomException(error_message, sys)


def upload_file_to_s3(file_path: str, bucket_name: str = S3_BUCKET_NAME, s3_key: Optional[str] = None) -> str:
    """
    Uploads a local file to an S3 bucket and returns the S3 URI.

    :param file_path: Path to the local file to upload.
    :param bucket_name: Name of the S3 bucket.
    :param s3_key: The S3 key (destination path) for the file. Defaults to filename.
    :return: The public S3 URI of the uploaded file.
    """
    if s3_key is None:
        # Use the base filename if no specific key is provided
        s3_key = os.path.basename(file_path)

    try:
        s3_client = _get_s3_client()
        
        logging.info(f"Attempting to upload {file_path} to s3://{bucket_name}/{s3_key}")
        
        # Upload the file
        s3_client.upload_file(file_path, bucket_name, s3_key)
        
        s3_uri = f"s3://{bucket_name}/{s3_key}"
        logging.info(f"File uploaded successfully. S3 URI: {s3_uri}")
        
        return s3_uri

    except Exception as e:
        # Crucial: Log the full error from boto3
        error_message = f"Failed to upload {file_path} to {bucket_name}/{s3_key}. Error: {e}"
        logging.error(error_message)
        raise CustomException(error_message, sys)


def download_file_from_s3(s3_key: str, local_path: str, bucket_name: str = S3_BUCKET_NAME) -> str:
    """
    Downloads a file from an S3 bucket to a local path.

    :param s3_key: The S3 key (source path) of the file.
    :param local_path: The local destination path for the downloaded file.
    :param bucket_name: Name of the S3 bucket.
    :return: The local path of the downloaded file.
    """
    try:
        # Ensure the local directory exists
        os.makedirs(os.path.dirname(local_path), exist_ok=True)
        
        s3_client = _get_s3_client()
        
        logging.info(f"Attempting to download s3://{bucket_name}/{s3_key} to {local_path}")
        
        # Download the file
        s3_client.download_file(bucket_name, s3_key, local_path)
        
        logging.info(f"File downloaded successfully to: {local_path}")
        
        return local_path

    except Exception as e:
        # Important: Boto3 download_file often raises FileNotFoundError if the S3 key doesn't exist
        error_message = f"Failed to download {s3_key} from {bucket_name}. Error: {e}"
        logging.error(error_message)
        raise CustomException(error_message, sys)

# End of src/utils/s3_uploader.py
