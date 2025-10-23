import logging
import os
from datetime import datetime

# Define the log file name with current date and time
LOG_FILE = f"{datetime.now().strftime('%m_%d_%Y_%H_%M_%S')}.log"

# Define the directory for log files
logs_path = os.path.join(os.getcwd(), "logs")
os.makedirs(logs_path, exist_ok=True) # Create the logs directory if it doesn't exist

LOG_FILE_PATH = os.path.join(logs_path, LOG_FILE)

# Set up the basic configuration for logging
logging.basicConfig(
    filename=LOG_FILE_PATH,
    format="[ %(asctime)s ] %(lineno)d %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO, # Set the minimum logging level to INFO
)

# Define the 'logger' instance for external use
# This is the object that 'mongodb_ops.py' will successfully import.
logger = logging.getLogger('ClimateVisibilityLogger')

# Additionally, set up a StreamHandler to output INFO level messages to the console
# This is helpful when running scripts manually
stream_handler = logging.StreamHandler()
stream_handler.setFormatter(logging.Formatter("[ %(levelname)s ] %(message)s"))
logger.addHandler(stream_handler) 
logger.setLevel(logging.INFO)

# Example usage in this module (for testing the logger itself)
logger.info("Logger configuration successfully initialized.")
