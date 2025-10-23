# app.py (FEATURE NAMES CORRECTED)

import pickle
import numpy as np
import pandas as pd
from flask import Flask, request, render_template, jsonify
import os
import sys
from src.utils.exception import CustomException 
from src.utils.logger import logging 

# --- PATH DEFINITIONS (KEEPING THE PREVIOUS CORRECTION) ---
ARTIFACT_ROOT_PATH = os.path.join(os.getcwd(), 'artifacts')
PREPROCESSOR_PATH = os.path.join(ARTIFACT_ROOT_PATH, 'data_transformation_artifact', 'preprocessor.pkl')
MODEL_PATH = os.path.join(ARTIFACT_ROOT_PATH, 'model.pkl') 

app = Flask(__name__)

# --- ARTIFACT LOADING ---
try:
    logging.info("Loading model and preprocessor artifacts...")
    with open(PREPROCESSOR_PATH, 'rb') as f:
        preprocessor = pickle.load(f)
    with open(MODEL_PATH, 'rb') as f:
        model = pickle.load(f)
    logging.info("Artifacts loaded successfully.")
except Exception as e:
    logging.error(f"Error loading artifacts: {e}")
    raise CustomException(e, sys)

# --- FLASK ROUTES ---
@app.route('/')
def home():
    return render_template('index.html')


@app.route('/predict', methods=['POST'])
def predict():
    """Handles the prediction request with the correct 5 features."""
    try:
        # 1. Get all 5 features from the web form
        drybulbtempf = float(request.form['drybulbtempf'])
        relativehumidity = float(request.form['relativehumidity'])
        windspeed = float(request.form['windspeed'])
        winddirection = float(request.form['winddirection'])
        sealevelpressure = float(request.form['sealevelpressure'])
        
        # 2. Create DataFrame for Preprocessing
        # Column names MUST match the features the preprocessor was trained on.
        input_data = pd.DataFrame({
            'DRYBULBTEMPF': [drybulbtempf],
            'RelativeHumidity': [relativehumidity],
            'WindSpeed': [windspeed],
            'WindDirection': [winddirection],
            'SeaLevelPressure': [sealevelpressure]
        })

        logging.info(f"Input data received: {input_data.to_dict('records')}")
        
        # 3. Apply Preprocessor (Handles scaling, encoding, etc.)
        transformed_data = preprocessor.transform(input_data)
        
        # 4. Make Prediction
        prediction_result = model.predict(transformed_data)[0]
        final_prediction = round(prediction_result, 2)
        
        logging.info(f"Prediction made: {final_prediction}")
        
        # 5. Return result to the user
        return render_template(
            'index.html', 
            prediction_text=f"The Predicted Climate Visibility is: {final_prediction} units"
        )

    except Exception as e:
        error_message = f"Prediction failed: Please ensure all 5 input values are numerical and correct. Error: {e}"
        logging.error(f"Error during prediction: {e}")
        return render_template('index.html', prediction_text=error_message)


if __name__ == "__main__":
    # Print the explicit URL for easy access
    print("\n---------------------------------------------------------")
    print(">> Flask App running! Access at: http://127.0.0.1:5000/")
    print("---------------------------------------------------------")
    app.run(host="0.0.0.0", port=5000, debug=True)