import streamlit as st
import pandas as pd
import numpy as np
import os
import json
from datetime import datetime, timedelta
import pickle
from model_training import train_model
from utils import (load_model_and_scaler, get_prediction, get_risk_category, 
                  get_recommendations, save_prediction, load_predictions,
                  plot_risk_gauge, plot_feature_comparison, plot_step_history,
                  generate_educational_content)

# Page configuration
st.set_page_config(
    page_title="GlucoPredict - Diabetes Risk Assessment",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Check if model exists, if not, train the model
if not os.path.exists('model.pkl') or not os.path.exists('scaler.pkl'):
    with st.spinner('Training the model. This may take a moment...'):
        train_model()
    st.success('Model trained successfully!')

# Load the model and scaler
model, scaler = load_model_and_scaler()

# Initialize session state
if 'step_history' not in st.session_state:
    st.session_state.step_history = []
    
if 'show_results' not in st.session_state:
    st.session_state.show_results = False
    
if 'current_prediction' not in st.session_state:
    st.session_state.current_prediction = None

# Function to generate dates for the last 7 days
def generate_last_seven_days():
    today = datetime.now()
    return [(today - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(7)]

# Sidebar 
with st.sidebar:
    st.title("GlucoPredict")
    st.markdown("### Your Diabetes Risk Assessment Tool")
    
    st.markdown("---")
    
    # Navigation
    page = st.radio(
        "Navigation",
        ["Risk Assessment", "Step Tracker", "History", "Learn About Diabetes"]
    )
    
    st.markdown("---")
    
    # About section
    st.markdown("### About GlucoPredict")
    st.markdown(
        "GlucoPredict helps you assess your risk "
        "of developing diabetes based on your health metrics."
    )

# Main content
if page == "Risk Assessment":
    st.title("Diabetes Risk Assessment")
    
    # Two-column layout
    col1, col2 = st.columns([2, 1])
    
    with col2:
        st.markdown("### Medical Consultation")
        st.markdown("Regular check-ups are essential.")
        
        st.markdown("### Healthy Lifestyle")
        st.markdown("Diet and exercise are key to prevention.")
    
    with col1:
        st.markdown("### Enter Your Health Information")
        st.markdown("Please provide accurate information for reliable assessment.")
        
        # Create the form
        with st.form("risk_assessment_form"):
            # Layout in two columns
            col_left, col_right = st.columns(2)
            
            with col_left:
                pregnancies = st.number_input("Number of Pregnancies", min_value=0, max_value=20, value=0)
                glucose = st.number_input("Glucose Level (mg/dL)", min_value=0, max_value=300, value=100)
                blood_pressure = st.number_input("Blood Pressure (mm Hg)", min_value=0, max_value=200, value=70)
                skin_thickness = st.number_input("Skin Thickness (mm)", min_value=0, max_value=100, value=20)
            
            with col_right:
                insulin = st.number_input("Insulin Level (mu U/ml)", min_value=0, max_value=900, value=80)
                bmi = st.number_input("BMI", min_value=0.0, max_value=70.0, value=25.0)
                dpf = st.number_input("Diabetes Pedigree Function", min_value=0.0, max_value=3.0, value=0.5)
                age = st.number_input("Age", min_value=0, max_value=120, value=30)
                step_count = st.number_input("Daily Step Count", min_value=0, max_value=50000, value=5000)
            
            # Submit button
            submitted = st.form_submit_button("Calculate Risk")
            
            if submitted:
                # Prepare input data
                input_data = {
                    "Pregnancies": pregnancies,
                    "Glucose": glucose,
                    "BloodPressure": blood_pressure,
                    "SkinThickness": skin_thickness,
                    "Insulin": insulin,
                    "BMI": bmi,
                    "DiabetesPedigreeFunction": dpf,
                    "Age": age
                }
                
                # Add step count for recommendations
                input_data_with_steps = input_data.copy()
                input_data_with_steps["StepCount"] = step_count
                
                # Get prediction
                prediction, prediction_proba = get_prediction(input_data, model, scaler)
                
                # Get risk category
                risk_category, risk_color = get_risk_category(prediction_proba)
                
                # Get recommendations
                recommendations = get_recommendations(input_data_with_steps, prediction_proba)
                
                # Save prediction
                save_prediction(input_data_with_steps, prediction, prediction_proba, risk_category)
                
                # Store current prediction in session state
                st.session_state.current_prediction = {
                    "input_data": input_data_with_steps,
                    "prediction": prediction,
                    "prediction_proba": prediction_proba,
                    "risk_category": risk_category,
                    "risk_color": risk_color,
                    "recommendations": recommendations
                }
                
                # Set show_results to True
                st.session_state.show_results = True
    
    # Display results if available
    if st.session_state.show_results and st.session_state.current_prediction:
        st.markdown("---")
        st.markdown("## Your Risk Assessment Results")
        
        result = st.session_state.current_prediction
        
        # Display risk category with color
        st.markdown(f"### Risk Category: <span style='color:{result['risk_color']}'>{result['risk_category']}</span>", unsafe_allow_html=True)
        
        # Display visualizations
        col1, col2 = st.columns(2)
        
        with col1:
            # Risk gauge
            st.plotly_chart(plot_risk_gauge(result['prediction_proba']), use_container_width=True)
        
        with col2:
            # Feature comparison
            st.plotly_chart(plot_feature_comparison(result['input_data']), use_container_width=True)
        
        # Recommendations
        st.markdown("### Recommendations")
        for i, recommendation in enumerate(result['recommendations']):
            st.markdown(f"{i+1}. {recommendation}")
        
        # Reset button
        if st.button("Start New Assessment"):
            st.session_state.show_results = False
            st.session_state.current_prediction = None
            st.rerun()

elif page == "Step Tracker":
    st.title("Daily Step Count Tracker")
    
    col1, col2 = st.columns([2, 1])
    
    with col2:
        st.markdown("### Stay Active")
        st.markdown("""
        ### Benefits of Regular Walking
        - Helps maintain a healthy weight
        - Lowers blood sugar levels
        - Improves cardiovascular health
        - Reduces stress and anxiety
        """)
    
    with col1:
        st.markdown("### Track Your Daily Steps")
        st.markdown("Regular physical activity is key to preventing diabetes.")
        
        # Get the last 7 days
        last_seven_days = generate_last_seven_days()
        
        # Form for adding steps
        with st.form("step_tracker_form"):
            date = st.selectbox("Select Date", last_seven_days)
            steps = st.number_input("Number of Steps", min_value=0, max_value=50000, value=5000)
            
            submitted = st.form_submit_button("Add Steps")
            
            if submitted:
                # Check if date already exists in history
                date_exists = False
                for i, entry in enumerate(st.session_state.step_history):
                    if entry['date'] == date:
                        st.session_state.step_history[i]['steps'] = steps
                        date_exists = True
                        break
                
                # If date doesn't exist, add a new entry
                if not date_exists:
                    st.session_state.step_history.append({
                        'date': date,
                        'steps': steps
                    })
                
                # Sort the history by date
                st.session_state.step_history.sort(key=lambda x: x['date'], reverse=True)
                
                st.success(f"Added {steps} steps for {date}")
        
        # Display step history
        if st.session_state.step_history:
            st.markdown("### Your Step History")
            
            # Plot step history
            step_plot = plot_step_history(st.session_state.step_history)
            if step_plot:
                st.plotly_chart(step_plot, use_container_width=True)
            
            # Show as a table
            step_df = pd.DataFrame(st.session_state.step_history)
            step_df.columns = ['Date', 'Steps']
            st.dataframe(step_df, use_container_width=True)
            
            # Calculate statistics
            avg_steps = sum(entry['steps'] for entry in st.session_state.step_history) / len(st.session_state.step_history)
            max_steps = max(entry['steps'] for entry in st.session_state.step_history)
            
            st.markdown(f"**Average Steps**: {avg_steps:.0f} steps per day")
            st.markdown(f"**Maximum Steps**: {max_steps} steps")
            
            if avg_steps < 5000:
                st.warning("Your average step count is below the recommended minimum.")
            elif avg_steps >= 7000:
                st.success("Great job! You're meeting the recommended minimum steps.")
            else:
                st.info("Try to reach at least 7,000 steps per day for better health.")
        else:
            st.info("No step data available. Start tracking your steps today!")

elif page == "History":
    st.title("Your Assessment History")
    
    # Load prediction history
    predictions = load_predictions()
    
    if predictions:
        st.markdown(f"### You have {len(predictions)} saved assessments")
        
        # Create a DataFrame for the predictions
        df = pd.DataFrame([
            {
                "Date": pred["timestamp"],
                "Risk": "High" if pred["probability"] >= 0.7 else "Medium" if pred["probability"] >= 0.3 else "Low",
                "Probability": f"{pred['probability']*100:.1f}%",
                "Glucose": pred["inputs"]["Glucose"],
                "BMI": pred["inputs"]["BMI"],
                "Age": pred["inputs"]["Age"],
                "Steps": pred["inputs"].get("StepCount", "N/A")
            } for pred in predictions
        ])
        
        # Display the DataFrame
        st.dataframe(df, use_container_width=True)
        
        # Plot risk probability over time
        st.markdown("### Risk Probability Over Time")
        
        import plotly.graph_objects as go
        
        dates = [pred["timestamp"] for pred in predictions]
        probabilities = [pred["probability"] * 100 for pred in predictions]
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=dates,
            y=probabilities,
            mode='lines+markers',
            name='Risk Probability',
            line=dict(color='#2193b0', width=2),
            marker=dict(size=8, color=[
                '#4CAF50' if p < 30 else '#FF9800' if p < 70 else '#F44336' 
                for p in probabilities
            ]),
        ))
        
        # Add reference lines for risk categories
        if len(dates) > 1:
            fig.add_shape(
                type="line",
                x0=min(dates),
                y0=30,
                x1=max(dates),
                y1=30,
                line=dict(color="#FF9800", width=1, dash="dash"),
            )
            
            fig.add_shape(
                type="line",
                x0=min(dates),
                y0=70,
                x1=max(dates),
                y1=70,
                line=dict(color="#F44336", width=1, dash="dash"),
            )
        
        fig.update_layout(
            title="Your Risk Probability Over Time",
            xaxis_title="Date",
            yaxis_title="Risk Probability (%)",
            height=400,
            margin=dict(l=20, r=20, t=50, b=20),
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Comparison with previous assessments
        if len(predictions) > 1:
            st.markdown("### Comparing Your Latest Assessment")
            
            # Get the latest and previous assessments
            latest = predictions[-1]
            previous = predictions[-2]
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("#### Latest Assessment")
                st.markdown(f"**Date**: {latest['timestamp']}")
                st.markdown(f"**Risk Probability**: {latest['probability']*100:.1f}%")
                st.markdown(f"**Risk Category**: {latest['risk_category']}")
                
                # Create a DataFrame for the latest inputs
                latest_df = pd.DataFrame({
                    "Metric": list(latest["inputs"].keys()),
                    "Value": list(latest["inputs"].values())
                })
                
                st.dataframe(latest_df, use_container_width=True)
            
            with col2:
                st.markdown("#### Previous Assessment")
                st.markdown(f"**Date**: {previous['timestamp']}")
                st.markdown(f"**Risk Probability**: {previous['probability']*100:.1f}%")
                st.markdown(f"**Risk Category**: {previous['risk_category']}")
                
                # Create a DataFrame for the previous inputs
                previous_df = pd.DataFrame({
                    "Metric": list(previous["inputs"].keys()),
                    "Value": list(previous["inputs"].values())
                })
                
                st.dataframe(previous_df, use_container_width=True)
            
            # Calculate and display changes
            st.markdown("#### Changes Since Last Assessment")
            
            risk_change = latest["probability"] - previous["probability"]
            risk_change_text = f"**Risk Probability**: {'Increased' if risk_change > 0 else 'Decreased'} by {abs(risk_change)*100:.1f}%"
            
            if risk_change > 0.05:
                st.error(risk_change_text)
            elif risk_change < -0.05:
                st.success(risk_change_text)
            else:
                st.info(f"{risk_change_text} (minimal change)")
            
            # Compare key metrics
            metrics_to_compare = ["Glucose", "BMI", "BloodPressure", "StepCount"]
            
            for metric in metrics_to_compare:
                if metric in latest["inputs"] and metric in previous["inputs"]:
                    change = latest["inputs"][metric] - previous["inputs"][metric]
                    change_text = f"**{metric}**: {'Increased' if change > 0 else 'Decreased'} by {abs(change):.1f}"
                    
                    if (metric == "Glucose" and change > 10) or \
                       (metric == "BMI" and change > 1) or \
                       (metric == "BloodPressure" and change > 5) or \
                       (metric == "StepCount" and change < -1000):
                        st.error(change_text)
                    elif (metric == "Glucose" and change < -10) or \
                         (metric == "BMI" and change < -1) or \
                         (metric == "BloodPressure" and change < -5) or \
                         (metric == "StepCount" and change > 1000):
                        st.success(change_text)
                    else:
                        st.info(f"{change_text} (minimal change)")
    else:
        st.info("No assessment history available. Complete an assessment to see your history.")
        st.markdown("### Time to get your first assessment")

elif page == "Learn About Diabetes":
    st.title("Learn About Diabetes")
    
    col1, col2 = st.columns([2, 1])
    
    with col2:
        st.markdown("### Diabetes Monitoring")
        st.markdown("Regular monitoring is essential for diabetes management.")
        
        st.markdown("### Healthy Lifestyle")
        st.markdown("Diet, exercise, and weight management are key to prevention.")
    
    with col1:
        # Load educational content
        content = generate_educational_content()
        
        # Display content
        for section, info in content.items():
            st.markdown(f"### {section}")
            
            if isinstance(info, list):
                for item in info:
                    st.markdown(f"- {item}")
            else:
                st.markdown(info)
            
            st.markdown("---")