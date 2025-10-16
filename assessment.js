document.addEventListener('DOMContentLoaded', function() {
    const assessmentForm = document.getElementById('risk-assessment-form');
    const assessmentResults = document.getElementById('assessment-results');
    const newAssessmentBtn = document.getElementById('new-assessment-btn');
    
    // Handle form submission
    if (assessmentForm) {
        assessmentForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            if (!validateForm('risk-assessment-form')) {
                showNotification('Please fill in all required fields.', 'error');
                return;
            }
            
            // Get form data
            const formData = new FormData(assessmentForm);
            const formDataObj = {};
            
            for (const [key, value] of formData.entries()) {
                formDataObj[key] = Number(value);
            }
            
            // Make API request
            const result = await apiRequest('/api/assessment', 'POST', formDataObj);
            
            if (result) {
                displayResults(result);
            }
        });
    }
    
    // Handle new assessment button
    if (newAssessmentBtn) {
        newAssessmentBtn.addEventListener('click', function() {
            assessmentResults.classList.add('hidden');
            assessmentForm.reset();
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }
    
    // Check if we have results from the backend
    async function checkForResults() {
        const urlParams = new URLSearchParams(window.location.search);
        if (urlParams.has('result')) {
            const resultId = urlParams.get('result');
            const result = await apiRequest(`/api/assessment/${resultId}`);
            
            if (result) {
                displayResults(result);
            }
        }
    }
    
    // Display risk assessment results
    function displayResults(result) {
        // Set risk category
        document.getElementById('risk-category').style.borderColor = result.risk_color;
        document.getElementById('risk-category-text').textContent = result.risk_category;
        document.getElementById('risk-category-text').style.color = result.risk_color;
        document.getElementById('risk-probability').textContent = (result.prediction_proba * 100).toFixed(1);
        
        // Create risk gauge chart
        createRiskGauge(result.prediction_proba);
        
        // Create feature comparison chart
        createFeatureComparison(result.input_data);
        
        // Populate recommendations
        const recommendationsList = document.getElementById('recommendations-list');
        recommendationsList.innerHTML = '';
        
        result.recommendations.forEach((recommendation, index) => {
            const li = document.createElement('li');
            li.textContent = recommendation;
            recommendationsList.appendChild(li);
        });
        
        // Show results
        assessmentResults.classList.remove('hidden');
        assessmentResults.scrollIntoView({ behavior: 'smooth' });
    }
    
    // Create risk gauge chart
    function createRiskGauge(probability) {
        const gaugeData = {
            value: probability * 100,
            title: { text: "Diabetes Risk (%)" },
            type: "indicator",
            mode: "gauge+number",
            gauge: {
                axis: { range: [0, 100] },
                bar: { color: "darkblue" },
                bgcolor: "white",
                borderwidth: 2,
                bordercolor: "gray",
                steps: [
                    { range: [0, 30], color: "#4CAF50" },
                    { range: [30, 70], color: "#FF9800" },
                    { range: [70, 100], color: "#F44336" }
                ],
                threshold: {
                    line: { color: "red", width: 4 },
                    thickness: 0.75,
                    value: probability * 100
                }
            }
        };
        
        Plotly.newPlot('risk-gauge', [gaugeData], {
            height: 300,
            margin: { t: 50, b: 20, l: 20, r: 20 }
        });
    }
    
    // Create feature comparison chart
    function createFeatureComparison(inputData) {
        const features = ['Glucose', 'BloodPressure', 'BMI', 'StepCount'];
        const userValues = [
            inputData.Glucose,
            inputData.BloodPressure,
            inputData.BMI,
            inputData.StepCount
        ];
        
        // Define healthy ranges
        const healthyMins = [70, 60, 18.5, 7000];
        const healthyMaxs = [99, 80, 24.9, 10000];
        
        // Calculate percentages
        let percentages = [];
        let colors = [];
        
        for (let i = 0; i < userValues.length; i++) {
            let percentage;
            if (userValues[i] < healthyMins[i]) {
                percentage = (userValues[i] / healthyMins[i]) * 100;
            } else if (userValues[i] > healthyMaxs[i]) {
                percentage = (healthyMaxs[i] / userValues[i]) * 100;
            } else {
                percentage = 100;
            }
            percentages.push(percentage);
            
            // Determine color based on percentage
            let color;
            if (percentage >= 80) {
                color = '#4CAF50';
            } else if (percentage >= 50) {
                color = '#FF9800';
            } else {
                color = '#F44336';
            }
            colors.push(color);
        }
        
        const comparisonData = {
            x: features,
            y: percentages,
            type: 'bar',
            text: userValues.map(value => value.toFixed(1)),
            textposition: 'auto',
            marker: {
                color: colors
            }
        };
        
        Plotly.newPlot('feature-comparison', [comparisonData], {
            title: 'Your Health Metrics (% of Healthy Range)',
            yaxis: {
                title: 'Percentage of Healthy Range',
                range: [0, 100]
            },
            height: 400
        });
    }
    
    // Check for results on page load
    checkForResults();
});