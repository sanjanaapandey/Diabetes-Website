document.addEventListener('DOMContentLoaded', function() {
    const stepTrackerForm = document.getElementById('step-tracker-form');
    const stepHistory = document.getElementById('step-history');
    const dateSelect = document.getElementById('date');
    const stepHistoryTable = document.getElementById('step-history-table');
    const avgStepsElement = document.getElementById('avg-steps');
    const maxStepsElement = document.getElementById('max-steps');
    const stepFeedback = document.getElementById('step-feedback');
    
    // Populate date dropdown with last 7 days
    function populateDateDropdown() {
        const dates = generateLast7Days();
        
        dates.forEach(date => {
            const option = document.createElement('option');
            option.value = date;
            option.textContent = formatDate(date);
            dateSelect.appendChild(option);
        });
    }
    
    // Handle form submission
    if (stepTrackerForm) {
        stepTrackerForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            if (!validateForm('step-tracker-form')) {
                showNotification('Please fill in all required fields.', 'error');
                return;
            }
            
            // Get form data
            const date = dateSelect.value;
            const steps = parseInt(document.getElementById('steps').value);
            
            // Make API request
            const result = await apiRequest('/api/step_tracker', 'POST', { date, steps });
            
            if (result) {
                showNotification(`Added ${steps} steps for ${formatDate(date)}`, 'success');
                loadStepHistory();
            }
        });
    }
    
    // Load step history
    async function loadStepHistory() {
        const stepHistoryData = await apiRequest('/api/step_history');
        
        if (stepHistoryData && stepHistoryData.length > 0) {
            // Show step history section
            stepHistory.classList.remove('hidden');
            
            // Populate table
            stepHistoryTable.innerHTML = '';
            
            stepHistoryData.forEach(entry => {
                const row = document.createElement('tr');
                
                const dateCell = document.createElement('td');
                dateCell.textContent = formatDate(entry.date);
                
                const stepsCell = document.createElement('td');
                stepsCell.textContent = entry.steps;
                
                row.appendChild(dateCell);
                row.appendChild(stepsCell);
                
                stepHistoryTable.appendChild(row);
            });
            
            // Calculate statistics
            const steps = stepHistoryData.map(entry => entry.steps);
            const avgSteps = steps.reduce((a, b) => a + b, 0) / steps.length;
            const maxSteps = Math.max(...steps);
            
            avgStepsElement.textContent = Math.round(avgSteps);
            maxStepsElement.textContent = maxSteps;
            
            // Update feedback
            stepFeedback.className = 'alert';
            
            if (avgSteps < 5000) {
                stepFeedback.classList.add('warning');
                stepFeedback.textContent = 'Your average step count is below the recommended minimum. Try to increase your daily activity.';
            } else if (avgSteps >= 7000) {
                stepFeedback.classList.add('success');
                stepFeedback.textContent = 'Great job! You\'re meeting or exceeding the recommended minimum steps per day.';
            } else {
                stepFeedback.classList.add('info');
                stepFeedback.textContent = 'You\'re on the right track! Try to reach at least 7,000 steps per day for better health.';
            }
            
            // Create chart
            createStepChart(stepHistoryData);
        }
    }
    
    // Create step history chart
    function createStepChart(stepHistoryData) {
        // Sort by date
        stepHistoryData.sort((a, b) => new Date(a.date) - new Date(b.date));
        
        const dates = stepHistoryData.map(entry => entry.date);
        const steps = stepHistoryData.map(entry => entry.steps);
        
        const data = {
            x: dates,
            y: steps,
            type: 'scatter',
            mode: 'lines+markers',
            line: {
                color: '#2193b0',
                width: 2
            },
            marker: {
                size: 8
            }
        };
        
        const layout = {
            title: 'Your Daily Step Count',
            xaxis: {
                title: 'Date'
            },
            yaxis: {
                title: 'Steps'
            },
            shapes: [{
                type: 'line',
                x0: dates[0],
                y0: 7000,
                x1: dates[dates.length - 1],
                y1: 7000,
                line: {
                    color: '#FF9800',
                    width: 1,
                    dash: 'dash'
                }
            }],
            annotations: [{
                x: dates[0],
                y: 7000,
                xref: 'x',
                yref: 'y',
                text: 'Recommended Minimum',
                showarrow: false,
                font: {
                    color: '#FF9800'
                },
                xanchor: 'left',
                yanchor: 'bottom'
            }],
            height: 400
        };
        
        Plotly.newPlot('step-chart', [data], layout);
    }
    
    // Initialize page
    populateDateDropdown();
    loadStepHistory();
});