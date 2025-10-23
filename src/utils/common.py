# src/utils/common.py

import os
import sys
import pickle
from sklearn.metrics import r2_score
from src.utils.exception import CustomException
from src.utils.logger import logging # Assuming logger setup is correct

def save_object(file_path, obj):
    """Saves a Python object (e.g., a model or preprocessor) to a file."""
    try:
        dir_path = os.path.dirname(file_path)
        os.makedirs(dir_path, exist_ok=True)
        
        with open(file_path, "wb") as file_obj:
            pickle.dump(obj, file_obj)
            
    except Exception as e:
        raise CustomException(e, sys)

def evaluate_models(X_train, y_train, X_test, y_test, models):
    """
    Trains and evaluates a dictionary of models and returns a report of R2 scores.
    """
    try:
        report = {}
        for model_name, model in models.items():
            
            logging.info(f"Training {model_name}...")
            # Train model
            model.fit(X_train, y_train) 
            
            # Predict on Test data
            y_test_pred = model.predict(X_test)
            
            # Calculate R2 Score
            test_model_score = r2_score(y_test, y_test_pred)
            
            report[model_name] = test_model_score
            logging.info(f"{model_name} Test R2 Score: {test_model_score:.4f}")
            
        return report

    except Exception as e:
        raise CustomException(e, sys)