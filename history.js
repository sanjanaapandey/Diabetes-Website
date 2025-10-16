document.addEventListener('DOMContentLoaded', function() {
    const historyContent = document.getElementById('history-content');
    
    // Load assessment history
    async function loadHistory() {
        const predictions = await apiRequest('/api/history');
        
        if (predictions && predictions.length > 0) {
            // Create history summary
            const historySummary = document.createElement('div');
            historySummary.className = 'history-summary';
            
            // Add heading
            const heading = document.createElement('h2');
            heading.textContent = `You have ${predictions.length} saved assessments`;
            historySummary.appendChild(heading);
            
            // Create table container
            const tableContainer = document.createElement('div');
            tableContainer.className = 'data-table-container';
            
            // Create table
            const table = document.createElement('table');
            table.className = 'data-table';
            
            // Create table header
            const thead = document.createElement('thead');
            const headerRow = document.createElement('tr');
            
            const headers = ['Date', 'Risk', 'Probability', 'Glucose', 'BMI', 'Age', 'Steps'];
            
            headers.forEach(headerText => {
                const th = document.createElement('th');
                th.textContent = headerText;
                headerRow.appendChild(th);
            });
            
            thead.appendChild(headerRow);
            table.appendChild(thead);
            
            // Create table body
            const tbody = document.createElement('tbody');
            
            predictions.forEach(pred => {
                const row = document.createElement('tr');
                
                // Date
                const dateCell = document.createElement('td');
                dateCell.textContent = pred.timestamp;
                row.appendChild(dateCell);
                
                // Risk
                const riskCell = document.createElement('td');
                let riskText;
                let riskClass;
                
                if (pred.probability >= 0.7) {
                    riskText = 'High';
                    riskClass = 'high-risk';
                } else if (pred.probability >= 0.3) {
                    riskText = 'Medium';
                    riskClass = 'medium-risk';
                } else {
                    riskText = 'Low';
                    riskClass = 'low-risk';
                }
                
                riskCell.textContent = riskText;
                riskCell.className = riskClass;
                row.appendChild(riskCell);
                
                // Probability
                const probCell = document.createElement('td');
                probCell.textContent = `${(pred.probability * 100).toFixed(1)}%`;
                row.appendChild(probCell);
                
                // Glucose
                const glucoseCell = document.createElement('td');
                glucoseCell.textContent = pred.inputs.Glucose;
                row.appendChild(glucoseCell);
                
                // BMI
                const bmiCell = document.createElement('td');
                bmiCell.textContent = pred.inputs.BMI;
                row.appendChild(bmiCell);
                
                // Age
                const ageCell = document.createElement('td');
                ageCell.textContent = pred.inputs.Age;
                row.appendChild(ageCell);
                
                // Steps
                const stepsCell = document.createElement('td');
                stepsCell.textContent = pred.inputs.StepCount || 'N/A';
                row.appendChild(stepsCell);
                
                tbody.appendChild(row);
            });
            
            table.appendChild(tbody);
            tableContainer.appendChild(table);
            historySummary.appendChild(tableContainer);
            
            // Create risk trend chart
            const chartHeading = document.createElement('h2');
            chartHeading.textContent = 'Risk Probability Over Time';
            historySummary.appendChild(chartHeading);
            
            const chartDiv = document.createElement('div');
            chartDiv.id = 'risk-trend-chart';
            historySummary.appendChild(chartDiv);
            
            // Add comparison section if more than one prediction
            if (predictions.length > 1) {
                createComparisonSection(historySummary, predictions);
            }
            
            historyContent.appendChild(historySummary);
            
            // Create the chart
            createRiskTrendChart(predictions);
        } else {
            // No history available
            const emptyState = document.createElement('div');
            emptyState.className = 'empty-state';
            
            const alertDiv = document.createElement('div');
            alertDiv.className = 'alert info';
            alertDiv.textContent = 'No assessment history available. Complete an assessment to see your history.';
            
            const heading = document.createElement('h2');
            heading.textContent = 'Time to get your first assessment';
            
            const assessmentLink = document.createElement('a');
            assessmentLink.href = 'assessment.html';
            assessmentLink.className = 'btn-primary';
            assessmentLink.textContent = 'Start Assessment';
            
            emptyState.appendChild(alertDiv);
            emptyState.appendChild(heading);
            emptyState.appendChild(assessmentLink);
            
            historyContent.appendChild(emptyState);
        }
    }
    
    // Create risk trend chart
    function createRiskTrendChart(predictions) {
        // Sort by date
        predictions.sort((a, b) => new Date(a.timestamp) - new Date(b.timestamp));
        
        const dates = predictions.map(pred => pred.timestamp);
        const probabilities = predictions.map(pred => pred.probability * 100);
        
        const colors = probabilities.map(p => {
            if (p < 30) return '#4CAF50';
            else if (p < 70) return '#FF9800';
            else return '#F44336';
        });
        
        const data = {
            x: dates,
            y: probabilities,
            type: 'scatter',
            mode: 'lines+markers',
            name: 'Risk Probability',
            line: {
                color: '#2193b0',
                width: 2
            },
            marker: {
                size: 8,
                color: colors
            }
        };
        
        const layout = {
            title: 'Your Risk Probability Over Time',
            xaxis: {
                title: 'Date'
            },
            yaxis: {
                title: 'Risk Probability (%)',
                range: [0, 100]
            },
            shapes: [
                {
                    type: 'line',
                    x0: dates[0],
                    y0: 30,
                    x1: dates[dates.length - 1],
                    y1: 30,
                    line: {
                        color: '#FF9800',
                        width: 1,
                        dash: 'dash'
                    }
                },
                {
                    type: 'line',
                    x0: dates[0],
                    y0: 70,
                    x1: dates[dates.length - 1],
                    y1: 70,
                    line: {
                        color: '#F44336',
                        width: 1,
                        dash: 'dash'
                    }
                }
            ],
            height: 400,
            margin: {
                l: 50,
                r: 20,
                t: 50,
                b: 50
            }
        };
        
        Plotly.newPlot('risk-trend-chart', [data], layout);
    }
    
    // Create comparison section
    function createComparisonSection(container, predictions) {
        const latest = predictions[predictions.length - 1];
        const previous = predictions[predictions.length - 2];
        
        const comparisonHeading = document.createElement('h2');
        comparisonHeading.textContent = 'Comparing Your Latest Assessment';
        container.appendChild(comparisonHeading);
        
        // Create comparison container
        const comparisonContainer = document.createElement('div');
        comparisonContainer.className = 'comparison-container';
        
        // Latest assessment card
        const latestCard = document.createElement('div');
        latestCard.className = 'comparison-card';
        
        const latestHeading = document.createElement('h3');
        latestHeading.textContent = 'Latest Assessment';
        latestCard.appendChild(latestHeading);
        
        latestCard.appendChild(createInfoParagraph('Date', latest.timestamp));
        latestCard.appendChild(createInfoParagraph('Risk Probability', `${(latest.probability*100).toFixed(1)}%`));
        latestCard.appendChild(createInfoParagraph('Risk Category', latest.risk_category));
        
        const latestTable = createInputsTable(latest.inputs);
        latestCard.appendChild(latestTable);
        
        // Previous assessment card
        const previousCard = document.createElement('div');
        previousCard.className = 'comparison-card';
        
        const previousHeading = document.createElement('h3');
        previousHeading.textContent = 'Previous Assessment';
        previousCard.appendChild(previousHeading);
        
        previousCard.appendChild(createInfoParagraph('Date', previous.timestamp));
        previousCard.appendChild(createInfoParagraph('Risk Probability', `${(previous.probability*100).toFixed(1)}%`));
        previousCard.appendChild(createInfoParagraph('Risk Category', previous.risk_category));
        
        const previousTable = createInputsTable(previous.inputs);
        previousCard.appendChild(previousTable);
        
        comparisonContainer.appendChild(latestCard);
        comparisonContainer.appendChild(previousCard);
        container.appendChild(comparisonContainer);
        
        // Create changes section
        const changesSection = document.createElement('div');
        changesSection.className = 'changes-section';
        
        const changesHeading = document.createElement('h3');
        changesHeading.textContent = 'Changes Since Last Assessment';
        changesSection.appendChild(changesHeading);
        
        // Risk probability change
        const riskChange = latest.probability - previous.probability;
        const riskChangeText = `Risk Probability: ${riskChange > 0 ? 'Increased' : 'Decreased'} by ${Math.abs(riskChange*100).toFixed(1)}%`;
        
        const riskChangeAlert = document.createElement('div');
        riskChangeAlert.className = 'alert';
        
        if (riskChange > 0.05) {
            riskChangeAlert.classList.add('error');
        } else if (riskChange < -0.05) {
            riskChangeAlert.classList.add('success');
        } else {
            riskChangeAlert.classList.add('info');
            riskChangeAlert.textContent = `${riskChangeText} (minimal change)`;
        }
        
        riskChangeAlert.innerHTML = `<strong>${riskChangeText}</strong>`;
        changesSection.appendChild(riskChangeAlert);
        
        // Compare key metrics
        const metricsToCompare = ['Glucose', 'BMI', 'BloodPressure', 'StepCount'];
        
        metricsToCompare.forEach(metric => {
            if (latest.inputs[metric] !== undefined && previous.inputs[metric] !== undefined) {
                const change = latest.inputs[metric] - previous.inputs[metric];
                const changeText = `${metric}: ${change > 0 ? 'Increased' : 'Decreased'} by ${Math.abs(change).toFixed(1)}`;
                
                const changeAlert = document.createElement('div');
                changeAlert.className = 'alert';
                
                if ((metric === 'Glucose' && change > 10) || 
                    (metric === 'BMI' && change > 1) || 
                    (metric === 'BloodPressure' && change > 5) || 
                    (metric === 'StepCount' && change < -1000)) {
                    changeAlert.classList.add('error');
                } else if ((metric === 'Glucose' && change < -10) || 
                           (metric === 'BMI' && change < -1) || 
                           (metric === 'BloodPressure' && change < -5) || 
                           (metric === 'StepCount' && change > 1000)) {
                    changeAlert.classList.add('success');
                } else {
                    changeAlert.classList.add('info');
                    changeAlert.textContent = `${changeText} (minimal change)`;
                }
                
                changeAlert.innerHTML = `<strong>${changeText}</strong>`;
                changesSection.appendChild(changeAlert);
            }
        });
        
        container.appendChild(changesSection);
    }
    
    // Helper function to create info paragraph
    function createInfoParagraph(label, value) {
        const p = document.createElement('p');
        p.innerHTML = `<strong>${label}:</strong> ${value}`;
        return p;
    }
    
    // Helper function to create inputs table
    function createInputsTable(inputs) {
        const table = document.createElement('table');
        table.className = 'data-table';
        
        const thead = document.createElement('thead');
        const headerRow = document.createElement('tr');
        
        const metricHeader = document.createElement('th');
        metricHeader.textContent = 'Metric';
        headerRow.appendChild(metricHeader);
        
        const valueHeader = document.createElement('th');
        valueHeader.textContent = 'Value';
        headerRow.appendChild(valueHeader);
        
        thead.appendChild(headerRow);
        table.appendChild(thead);
        
        const tbody = document.createElement('tbody');
        
        for (const [key, value] of Object.entries(inputs)) {
            const row = document.createElement('tr');
            
            const keyCell = document.createElement('td');
            keyCell.textContent = key;
            row.appendChild(keyCell);
            
            const valueCell = document.createElement('td');
            valueCell.textContent = value;
            row.appendChild(valueCell);
            
            tbody.appendChild(row);
        }
        
        table.appendChild(tbody);
        return table;
    }
    
    // Load history on page load
    loadHistory();
});