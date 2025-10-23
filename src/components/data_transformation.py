import sys
import os
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer

# Import Custom Utilities and Configuration
from src.utils.exception import CustomException
from src.utils.logger import logging
from src.utils.common import save_object # Utility to save the preprocessor object
from src.configuration.configuration import DataTransformationConfig # Configuration object

# --- CORRECTED TARGET COLUMN NAME BASED ON PROVIDED DATA ---
TARGET_COLUMN = 'target_feature' 
# Columns to exclude from feature matrix (IDs, keys, etc.)
COLUMNS_TO_DROP = ['station_id'] 

class DataTransformation:
    """
    Handles the entire data preprocessing and transformation pipeline.
    It creates, saves, and applies a ColumnTransformer.
    """
    def __init__(self):
        # Configuration is loaded internally
        self.config = DataTransformationConfig()

    def get_data_transformer_object(self) -> ColumnTransformer:
        """
        Creates and returns the data preprocessing ColumnTransformer object.
        This handles all feature engineering steps (imputation, scaling, encoding).
        """
        try:
            logging.info('Defining data transformation steps...')
            
            # --- Define Feature Types based on current sample data ---
            # Assuming 'temperature' and 'visibility' are your core numerical inputs.
            numerical_features = ['temperature', 'visibility']  
            categorical_features = [] # No categorical features in the current sample data

            # --- Numerical Pipeline ---
            numerical_pipeline = Pipeline(steps=[
                ('imputer', SimpleImputer(strategy='mean')),
                ('scaler', StandardScaler())
            ])
            logging.info(f"Numerical columns standardization: {numerical_features}")

            # --- Column Transformer ---
            # Combines the pipelines and applies them to the correct columns
            preprocessor = ColumnTransformer(
                [
                    ("num_pipeline", numerical_pipeline, numerical_features),
                    # We skip the categorical pipeline since the list is empty
                ],
                remainder='drop' # Drop all other columns (like station_id) explicitly
            )
            
            logging.info("ColumnTransformer object successfully created.")
            return preprocessor

        except Exception as e:
            raise CustomException(e, sys)

    def initiate_data_transformation(self, train_path: str, test_path: str):
        """
        Reads data, applies preprocessing, saves the transformer, and saves transformed arrays.
        """
        try:
            # 1. Read Data
            train_df = pd.read_csv(train_path)
            test_df = pd.read_csv(test_path)
            logging.info("Read train and test data completed.")

            # --- CRITICAL SANITY CHECK ---
            if TARGET_COLUMN not in train_df.columns:
                logging.error(f"Target column '{TARGET_COLUMN}' not found in training data. Available columns: {list(train_df.columns)}")
                raise CustomException(f"Target column '{TARGET_COLUMN}' not found in training data.", sys)
            # --- END CRITICAL SANITY CHECK ---

            # 2. Get Preprocessor Object
            preprocessor_obj = self.get_data_transformer_object()

            # 3. Separate Features and Target (Dropping ID and Target)
            # Drop the target column and any auxiliary ID columns from the input features
            train_cols_to_drop = [TARGET_COLUMN] + COLUMNS_TO_DROP
            test_cols_to_drop = [TARGET_COLUMN] + COLUMNS_TO_DROP
            
            input_feature_train_df = train_df.drop(columns=train_cols_to_drop, axis=1, errors='ignore')
            target_feature_train_df = train_df[TARGET_COLUMN]

            input_feature_test_df = test_df.drop(columns=test_cols_to_drop, axis=1, errors='ignore')
            target_feature_test_df = test_df[TARGET_COLUMN]
            logging.info("Separated features and target variables.")

            # 4. Apply Transformation
            logging.info("Applying preprocessing object on training and testing dataframes.")
            
            # fit_transform on train, transform on test
            input_feature_train_arr = preprocessor_obj.fit_transform(input_feature_train_df)
            input_feature_test_arr = preprocessor_obj.transform(input_feature_test_df)

            # Combine transformed features with target (y)
            train_arr = np.c_[input_feature_train_arr, np.array(target_feature_train_df)]
            test_arr = np.c_[input_feature_test_arr, np.array(target_feature_test_df)]

            # 5. Save Artifacts
            os.makedirs(self.config.root_dir, exist_ok=True)
            
            # FIX: Changed PREPROCESSOR_FILE_NAME to the conventional preprocessor_obj_file_path
            preprocessor_filepath = os.path.join(self.config.root_dir, self.config.preprocessor_obj_file_path)
            save_object(file_path=preprocessor_filepath, obj=preprocessor_obj)
            logging.info(f"Preprocessor object saved to: {preprocessor_filepath}")

            transformed_train_filepath = os.path.join(self.config.root_dir, 'train_transformed.npy')
            transformed_test_filepath = os.path.join(self.config.root_dir, 'test_transformed.npy')
            
            np.save(transformed_train_filepath, train_arr)
            np.save(transformed_test_filepath, test_arr)
            logging.info("Transformed train and test arrays saved.")

            # 6. Return Paths
            return (
                transformed_train_filepath,
                transformed_test_filepath,
                preprocessor_filepath,
                self.config.root_dir
            )

        except Exception as e:
            raise CustomException(e, sys)
