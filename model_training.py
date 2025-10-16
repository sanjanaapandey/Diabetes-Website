import pandas as pd
import numpy as np
import pickle
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import BaggingClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score

def train_model():
    """Trains the diabetes prediction model"""
    # Load the dataset
    df = pd.read_csv("assets/synthetic_diabetes.csv")
    
    # Handle negative values
    for column in ['SkinThickness', 'Insulin', 'BMI', 'Glucose', 'BloodPressure']:
        df[column] = df[column].apply(lambda x: max(0, x))
    
    # Convert Outcome to binary (0 or 1)
    df["Outcome"] = (df["Outcome"] >= 0.5).astype(int)
    
    # Split data into features and target
    X = df.drop(columns=["Outcome"])
    y = df["Outcome"]
    
    # Split dataset into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Standardize features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Create and train model
    model = BaggingClassifier(
        estimator=DecisionTreeClassifier(), 
        n_estimators=50, 
        random_state=42
    )
    model.fit(X_train_scaled, y_train)
    
    # Evaluate model
    y_pred = model.predict(X_test_scaled)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"Model Accuracy: {accuracy:.4f}")
    
    # Save model and scaler
    with open('model.pkl', 'wb') as model_file:
        pickle.dump(model, model_file)
    
    with open('scaler.pkl', 'wb') as scaler_file:
        pickle.dump(scaler, scaler_file)
    
    return accuracy

if __name__ == "__main__":
    train_model()