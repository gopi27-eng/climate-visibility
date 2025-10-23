# src/components/model_training.py

import sys
import os
import numpy as np
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import GridSearchCV

# Import Custom Utilities and Configuration
from src.utils.exception import CustomException
from src.utils.logger import logging
from src.utils.common import save_object, evaluate_models 
from src.configuration.configuration import ModelTrainerConfig 


class ModelTrainer:
    """
    Handles training, evaluating, and saving the best machine learning model.
    """
    def __init__(self, config: ModelTrainerConfig):
        # Configuration is passed via dependency injection 
        self.config = config

    # FIX: Ensure this method signature is CORRECT. 
    # The 'self' argument is always the first, making the total number of expected 
    # arguments 4 (self + 3 positional arguments).
    def initiate_model_training(self, train_path: str, test_path: str, preprocessor_path: str):
        """
        Loads data, trains multiple models, selects the best one, and saves it.

        :param train_path: Path to the transformed training NumPy array (.npy).
        :param test_path: Path to the transformed testing NumPy array (.npy).
        :param preprocessor_path: Path to the saved ColumnTransformer (.pkl).
        :returns: Path to the best saved model artifact.
        """
        try:
            logging.info("Loading training and testing data arrays.")
            # 1. Load Data
            train_arr = np.load(train_path)
            test_arr = np.load(test_path)

            # Separate features (X) and target (y)
            X_train, y_train, X_test, y_test = (
                train_arr[:, :-1],
                train_arr[:, -1],
                test_arr[:, :-1],
                test_arr[:, -1]
            )
            logging.info("Data loaded and split into features and targets.")

            # 2. Define Models 
            models = {
                "Linear Regression": LinearRegression(),
                "Decision Tree": DecisionTreeRegressor(random_state=42),
                "Random Forest": RandomForestRegressor(random_state=42),
                "Gradient Boosting": GradientBoostingRegressor(random_state=42)
            }
            
            # 3. Evaluate Models 
            logging.info("Starting model evaluation process.")
            model_report = evaluate_models(X_train=X_train, y_train=y_train, X_test=X_test, y_test=y_test, models=models)
            
            # Get the best model score and name
            best_model_score = max(model_report.values())
            best_model_name = list(model_report.keys())[list(model_report.values()).index(best_model_score)]
            
            best_model = models[best_model_name]
            
            logging.info(f"Best model found: {best_model_name} with R2 Score: {best_model_score:.4f}")

            # 4. Check for Acceptable Score
            # This line now works because model_r2_threshold is defined in ModelTrainerConfig
            if best_model_score < self.config.model_r2_threshold: 
                raise CustomException(f"Best model R2 score ({best_model_score:.4f}) is below the threshold ({self.config.model_r2_threshold}). Model training failed to meet criteria.", sys)

            # 5. Save Best Model
            os.makedirs(os.path.dirname(self.config.trained_model_file_path), exist_ok=True)

            save_object(
                file_path=self.config.trained_model_file_path,
                obj=best_model
            )
            logging.info(f"Best model ({best_model_name}) saved to {self.config.trained_model_file_path}")

            # Return the S3 URI for deployment/tracking purposes
            return self.config.trained_model_s3_uri 

        except Exception as e:
            raise CustomException(e, sys)