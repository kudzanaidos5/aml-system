"""
Anti Money Laundering Model Training Script (Fixed)
Based on the 'Anti Money Laundering with Outlier Detection' 

This script:
1. Loads and preprocesses the AML dataset
2. Trains an anomaly detection model 
3. Saves the model as a pickle file for use in a Streamlit application
"""

import pandas as pd
import numpy as np
import pickle
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
import os

# Load the dataset
print("Loading dataset...")
df = pd.read_csv('aml.csv')

# Display basic info about the dataset
print(f"Dataset shape: {df.shape}")
print("Dataset columns:", df.columns.tolist())

# Check if 'SAR' exists in the dataset - this is the target column in the notebook
if 'SAR' in df.columns:
    print(f"Number of fraud transactions (SAR=1): {df['SAR'].sum()}")
    print(f"Fraud percentage: {df['SAR'].mean() * 100:.2f}%")

# Drop unnecessary columns if they exist 
# 'step', 'nameOrig', 'nameDest' were in the original notebook
# We'll ignore the 'csrNotes' column since it has too many unique values causing encoding issues
columns_to_drop = ['csrNotes']
if set(columns_to_drop).issubset(df.columns):
    print(f"Dropping columns: {columns_to_drop}")
    df = df.drop(columns_to_drop, axis=1)

# Identify categorical columns
categorical_cols = [col for col in df.columns if df[col].dtype == 'object']
print(f"Categorical columns after dropping: {categorical_cols}")

# Split data into features and target
if 'SAR' in df.columns:
    # Keep SAR column for evaluation
    X = df.drop('SAR', axis=1)
    y = df['SAR']
else:
    X = df
    y = None

# Handle categorical data (one-hot encoding)
if categorical_cols:
    print("One-hot encoding categorical features...")
    # Get dummies with drop_first=True to reduce dimensionality
    X = pd.get_dummies(X, columns=categorical_cols, drop_first=True)

print(f"Data shape after preprocessing: {X.shape}")

# Split data into train & test sets
if y is not None:
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.15, random_state=42)
else:
    X_train, X_test = train_test_split(X, test_size=0.15, random_state=42)
    y_test = None

print(f"Training data shape: {X_train.shape}")
print(f"Testing data shape: {X_test.shape}")

# Create and train the model
print("Training Isolation Forest model...")
model = Pipeline([
    ('scaler', StandardScaler()),
    ('isolation_forest', IsolationForest(
        n_estimators=100,
        max_samples='auto',
        contamination=0.1,  # Assuming 10% anomalies as mentioned in the notebook
        random_state=42
    ))
])

# Fit the model
model.fit(X_train)

# Create and save preprocessing information for later use
preprocessing_info = {
    'categorical_columns': categorical_cols,
    'feature_names': X.columns.tolist()
}

# Save the trained model
print("Saving model to final_model.pkl...")
with open("final_model.pkl", "wb") as f:
    pickle.dump(model, f)

# Save preprocessing information
print("Saving preprocessing info to preprocessing_info.pkl...")
with open("preprocessing_info.pkl", "wb") as f:
    pickle.dump(preprocessing_info, f)

print("Model training and saving completed!")

# If we have test data with SAR labels, evaluate the model
if y_test is not None:
    print("\nEvaluating model performance...")
    # Get predictions (-1 for anomalies, 1 for normal)
    y_pred = model.predict(X_test)
    
    # Convert to 0 (normal) and 1 (anomaly) to match the SAR format
    y_pred_binary = np.where(y_pred == -1, 1, 0)
    
    # Calculate accuracy
    accuracy = np.mean(y_pred_binary == y_test)
    print(f"Accuracy: {accuracy:.4f}")
    
    # Calculate precision and recall for fraud detection
    true_positives = np.sum((y_pred_binary == 1) & (y_test == 1))
    false_positives = np.sum((y_pred_binary == 1) & (y_test == 0))
    false_negatives = np.sum((y_pred_binary == 0) & (y_test == 1))
    
    precision = true_positives / (true_positives + false_positives) if (true_positives + false_positives) > 0 else 0
    recall = true_positives / (true_positives + false_negatives) if (true_positives + false_negatives) > 0 else 0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0
    
    print(f"Precision: {precision:.4f}")
    print(f"Recall: {recall:.4f}")
    print(f"F1 Score: {f1:.4f}")
    
    # Create confusion matrix
    conf_matrix = np.array([
        [np.sum((y_pred_binary == 0) & (y_test == 0)), np.sum((y_pred_binary == 1) & (y_test == 0))],
        [np.sum((y_pred_binary == 0) & (y_test == 1)), np.sum((y_pred_binary == 1) & (y_test == 1))]
    ])
    
    print("\nConfusion Matrix:")
    print("                 Predicted No Fraud  Predicted Fraud")
    print(f"Actual No Fraud        {conf_matrix[0][0]}              {conf_matrix[0][1]}")
    print(f"Actual Fraud           {conf_matrix[1][0]}              {conf_matrix[1][1]}")