## 1\. `README.md`

This file provides a comprehensive overview of your project, its setup, and how to run the deployed application.

```markdown
# ☁️ Climate Visibility Prediction (End-to-End ML Project)

## Project Overview

This is an end-to-end Machine Learning project focused on predicting atmospheric visibility, a crucial factor in aviation security and operations (relevant to the aviation domain).

The project uses a regression model (selected as a **Decision Tree** or **Random Forest**) to predict the visibility distance based on key meteorological features. The pipeline covers all steps from data ingestion and transformation to model training and deployment via a Flask web application.

## 🚀 Deployment Status

The model is deployed locally using a **Flask** web framework and is currently serving predictions at the following address when the application is running:

$$\mathbf{http://127.0.0.1:5000/}$$

## 🛠️ Project Structure

The repository is organized into the following directories and files:

```

climate\_visiblity/
├── .gitignore          \# Files/folders ignored by Git
├── README.md           \# Project documentation
├── app.py              \# Flask application to serve the model
├── requirements.txt    \# All project dependencies
├── artifacts/          \# Directory containing trained pipeline components
│   ├── model.pkl       \# The trained ML model (e.g., Decision Tree Regressor)
│   └── data\_transformation\_artifact/
│       └── preprocessor.pkl \# The ColumnTransformer object for data scaling/encoding
├── src/                \# Source code for the ML pipeline
│   ├── components/
│   ├── utils/
│   └── pipeline/
└── templates/
└── index.html      \# HTML template for the web interface

````

## ⚙️ Setup and Installation

Follow these steps to set up the project environment and run the application.

### 1. Create and Activate Environment

```bash
conda create -p myenv python=3.10 -y
conda activate myenv
````

### 2\. Install Dependencies

Install all necessary packages using the `requirements.txt` file (you will need to create this file based on your environment, including `pandas`, `numpy`, `scikit-learn`, `flask`, etc.).

```bash
pip install -r requirements.txt
```

### 3\. Run the ML Training Pipeline (Prerequisite)

  * **Note:** You must run your main training script first to generate the necessary artifacts (`model.pkl` and `preprocessor.pkl`) in the `artifacts/` directory.

### 4\. Run the Flask Web Application

Execute the `app.py` file to start the web server:

```bash
python app.py
```

## 📝 Input Features

The deployed model expects five meteorological inputs, which must be provided via the web form:

| Feature Name | Description | Example Range |
| :--- | :--- | :--- |
| **DRYBULBTEMPF** | Air Temperature in Fahrenheit | 30 to 100 |
| **RelativeHumidity** | Air moisture percentage | 10 to 100 |
| **WindSpeed** | Wind velocity | 0 to 30 |
| **WindDirection** | Direction of the wind (in degrees) | 0 to 360 |
| **SeaLevelPressure** | Atmospheric pressure corrected to sea level | 29.50 to 30.50 |

## ⚠️ Known Issue: Overfitting

The initial pipeline run resulted in a Decision Tree model with a test $R^2$ score of **$1.0000$**. This indicates **severe overfitting**. While the deployment works, the model is not reliable for new data.

**Recommendation:** The next step is to perform **Hyperparameter Tuning** on a more generalized model like Random Forest, focusing on restricting complexity (e.g., `max_depth`) to improve generalization before productionizing.

