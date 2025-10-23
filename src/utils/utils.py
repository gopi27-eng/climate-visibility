import yaml
import os
import sys
# Import logger to record successful loads or failures
from utils.logger import logger 

def read_yaml(path_to_yaml: str) -> dict:
    """
    Reads a YAML file and returns its content as a dictionary.

    Args:
        path_to_yaml (str): The path to the YAML file (e.g., 'config/schema.yaml').

    Returns:
        dict: The content of the YAML file.
    
    Raises:
        FileNotFoundError: If the YAML file does not exist.
        yaml.YAMLError: If there is an issue parsing the YAML content.
    """
    if not os.path.exists(path_to_yaml):
        logger.error(f"YAML file not found at path: {path_to_yaml}")
        # Note: You can customize this error handling further with custom exceptions (like an 
        # exception.py file), but this is a solid start.
        raise FileNotFoundError(f"YAML file not found at path: {path_to_yaml}")
        
    try:
        with open(path_to_yaml, 'r') as yaml_file:
            # Use safe_load to avoid potential arbitrary code execution from the YAML file
            content = yaml.safe_load(yaml_file)
            logger.info(f"Successfully loaded YAML file: {path_to_yaml}")
            return content
    except yaml.YAMLError as e:
        logger.error(f"Error parsing YAML file {path_to_yaml}: {e}")
        raise yaml.YAMLError(f"Error parsing YAML file {path_to_yaml}: {e}")
    except Exception as e:
        logger.error(f"An unexpected error occurred while reading {path_to_yaml}: {e}")
        raise

if __name__ == '__main__':
    # --- Example Usage ---
    logger.info("Testing read_yaml function with config/schema.yaml")
    
    try:
        # Determine the project root to find the config folder 
        # (assuming config is in the project root)
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.abspath(os.path.join(current_dir, '..', '..'))
        
        # Access the schema file
        schema_path = os.path.join(project_root, 'config', 'schema.yaml')
        
        # Load the configuration
        schema_config = read_yaml(schema_path)
        
        print("\n--- Loaded Schema Configuration ---")
        print(yaml.dump(schema_config, indent=4))
        print("-----------------------------------")

    except Exception as e:
        logger.error(f"Test run failed: {e}")
