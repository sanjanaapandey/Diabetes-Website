import numpy as np
import pandas as pd
import pickle
import streamlit as st
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json
import os

def load_model_and_scaler():
    """Load the trained model and scaler"""
    try:
        with open('model.pkl', 'rb') as model_file:
            model = pickle.load(model_file)
            
        with open('scaler.pkl', 'rb') as scaler_file:
            scaler = pickle.load(scaler_file)
            
        return model, scaler
    except FileNotFoundError:
        st.error("Model files not found. Training new model...")
        return None, None

def get_prediction(input_data, model, scaler):
    """Get prediction from the model"""
    input_df = pd.DataFrame([input_data])
    input_scaled = scaler.transform(input_df)
    prediction = model.predict(input_scaled)[0]
    prediction_proba = model.predict_proba(input_scaled)[0][1]
    return prediction, prediction_proba

def get_risk_category(prediction_proba):
    """Determine risk category based on probability"""
    if prediction_proba < 0.3:
        return "Low Risk", "#4CAF50"  # Green
    elif prediction_proba < 0.7:
        return "Medium Risk", "#FF9800"  # Orange
    else:
        return "High Risk", "#F44336"  # Red

def get_recommendations(input_data, prediction_proba):
    """Get health recommendations"""
    recommendations = []
    
    # General recommendation
    recommendations.append("Schedule regular check-ups with your healthcare provider.")
    
    # Risk-based recommendations
    if prediction_proba >= 0.7:
        recommendations.append("Consult with a diabetes specialist as soon as possible.")
    
    # BMI-based recommendations
    if input_data["BMI"] >= 25:
        recommendations.append("Consider a structured weight management program.")
    
    # Glucose-based recommendations
    if input_data["Glucose"] > 100:
        recommendations.append("Monitor your blood sugar levels and consider dietary adjustments.")
    
    # Step count recommendations
    if input_data["StepCount"] < 5000:
        recommendations.append("Aim to increase your daily steps to at least 7,000-10,000 steps per day.")
    
    # Add lifestyle recommendations
    recommendations.append("Maintain a balanced diet rich in fruits, vegetables, and whole grains.")
    recommendations.append("Aim for at least 150 minutes of moderate physical activity each week.")
    
    return recommendations

def save_prediction(input_data, prediction, prediction_proba, risk_category):
    """Save the prediction to file"""
    # Create record
    prediction_record = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "inputs": input_data,
        "prediction": int(prediction),
        "probability": float(prediction_proba),
        "risk_category": risk_category
    }
    
    # Load existing predictions or create new list
    try:
        with open('predictions.json', 'r') as f:
            predictions = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        predictions = []
    
    # Add new prediction and save
    predictions.append(prediction_record)
    with open('predictions.json', 'w') as f:
        json.dump(predictions, f, indent=4)

def load_predictions():
    """Load previous predictions"""
    try:
        with open('predictions.json', 'r') as f:
            predictions = json.load(f)
        return predictions
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def plot_risk_gauge(prediction_proba):
    """Create a gauge chart for risk visualization"""
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=prediction_proba * 100,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "Diabetes Risk (%)", 'font': {'size': 24}},
        gauge={
            'axis': {'range': [0, 100], 'tickwidth': 1},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 30], 'color': '#4CAF50'},  # Green (low)
                {'range': [30, 70], 'color': '#FF9800'},  # Orange (medium)
                {'range': [70, 100], 'color': '#F44336'}  # Red (high)
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': prediction_proba * 100
            }
        }
    ))
    
    fig.update_layout(height=300, margin=dict(l=20, r=20, t=50, b=20))
    return fig

def plot_feature_comparison(input_data):
    """Plot user metrics vs. healthy ranges"""
    features = ['Glucose', 'BloodPressure', 'BMI', 'StepCount']
    user_values = [input_data['Glucose'], input_data['BloodPressure'], input_data['BMI'], input_data['StepCount']]
    
    # Healthy ranges
    healthy_mins = [70, 60, 18.5, 7000]
    healthy_maxs = [99, 80, 24.9, 10000]
    
    # Calculate percentages
    percentages = []
    for i, value in enumerate(user_values):
        if value < healthy_mins[i]:
            percentage = (value / healthy_mins[i]) * 100
        elif value > healthy_maxs[i]:
            percentage = (healthy_maxs[i] / value) * 100
        else:
            percentage = 100
        percentages.append(percentage)
    
    # Colors based on percentages
    colors = ['#4CAF50' if p >= 80 else '#FF9800' if p >= 50 else '#F44336' for p in percentages]
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=features,
        y=percentages,
        marker_color=colors,
        text=[f"{value:.1f}" for value in user_values],
        textposition='auto',
    ))
    
    fig.update_layout(
        title="Your Health Metrics (% of Healthy Range)",
        yaxis=dict(title="Percentage of Healthy Range", range=[0, 100]),
        height=400
    )
    
    return fig

def plot_step_history(step_history):
    """Plot step count history"""
    if not step_history:
        return None
    
    dates = [entry['date'] for entry in step_history]
    steps = [entry['steps'] for entry in step_history]
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=dates,
        y=steps,
        mode='lines+markers',
        line=dict(color='#2193b0', width=2),
        marker=dict(size=8),
    ))
    
    # Add reference line for recommended steps
    fig.add_shape(
        type="line",
        x0=min(dates),
        y0=7000,
        x1=max(dates),
        y1=7000,
        line=dict(color="#FF9800", width=1, dash="dash"),
    )
    
    fig.update_layout(
        title="Your Daily Step Count",
        xaxis_title="Date",
        yaxis_title="Steps",
        height=400
    )
    
    return fig

def generate_educational_content():
    """Generate educational content about diabetes"""
    content = {
        "What is Diabetes?": 
            "Diabetes is a chronic health condition that affects how your body turns food into energy. "
            "It occurs when your blood glucose is too high because your body can't make "
            "or effectively use insulin, a hormone made by the pancreas.",
        
        "Types of Diabetes": [
            "**Type 1 Diabetes**: The body doesn't produce insulin. Usually diagnosed in children and young adults.",
            "**Type 2 Diabetes**: The body doesn't use insulin properly. This is the most common type.",
            "**Gestational Diabetes**: Develops during pregnancy in women who don't already have diabetes."
        ],
        
        "Risk Factors": [
            "**Family History**: Having a parent or sibling with diabetes increases your risk.",
            "**Weight**: Being overweight or obese increases your risk.",
            "**Age**: Risk increases as you get older, especially after 45.",
            "**Physical Inactivity**: Less than 150 minutes of physical activity per week increases risk.",
            "**High Blood Pressure**: Blood pressure over 140/90 mm Hg is linked to increased risk."
        ],
        
        "Prevention Tips": [
            "**Maintain a Healthy Weight**: Losing even 7% of your body weight can reduce risk.",
            "**Stay Active**: Aim for at least 30 minutes of moderate physical activity daily.",
            "**Eat Healthy**: Focus on fruits, vegetables, whole grains, and lean proteins.",
            "**Monitor Health Metrics**: Regular check-ups can help catch early warning signs."
        ]
    }
    
    return content