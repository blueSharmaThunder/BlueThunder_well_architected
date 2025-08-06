// Fixed chart creation function
function createChartFixed(symbol, data) {
    const canvasId = `chart-${symbol}`;
    const ctx = document.getElementById(canvasId).getContext('2d');
    
    // Destroy existing chart if any
    if (charts[symbol]) {
        charts[symbol].destroy();
    }
    
    // Prepare historical data points with explicit x,y pairs
    const historicalData = data.chart_data.dates.map((date, i) => ({
        x: date,
        y: data.chart_data.prices[i]
    }));
    
    // Prepare datasets
    const datasets = [{
        label: 'Historical Price',
        data: historicalData,
        borderColor: '#3a7bd5',
        backgroundColor: 'rgba(58, 123, 213, 0.1)',
        borderWidth: 2,
        pointRadius: 0,
        pointHoverRadius: 5,
        tension: 0.1
    }];
    
    // Add prediction data if available
    if (data.quantum_analysis && data.predictions) {
        // Create prediction data with explicit date-price pairs
        const lastHistoricalDate = data.chart_data.dates[data.chart_data.dates.length - 1];
        const lastHistoricalPrice = data.chart_data.prices[data.chart_data.prices.length - 1];
        
        // Start prediction line from last historical point
        const predictionData = [{
            x: lastHistoricalDate,
            y: lastHistoricalPrice
        }];
        
        // Add all future prediction points with their correct dates
        data.predictions.dates.forEach((date, i) => {
            predictionData.push({
                x: date,
                y: data.predictions.prices[i].price
            });
        });
        
        datasets.push({
            label: 'Predicted Price',
            data: predictionData,
            borderColor: '#4ade80',
            backgroundColor: 'rgba(74, 222, 128, 0.1)',
            borderWidth: 2,
            borderDash: [5, 5],
            pointRadius: 0,
            pointHoverRadius: 5,
            tension: 0.1
        });
        
        // Upper confidence band
        const upperBandData = [{
            x: lastHistoricalDate,
            y: lastHistoricalPrice
        }];
        
        data.predictions.dates.forEach((date, i) => {
            upperBandData.push({
                x: date,
                y: data.predictions.prices[i].upper
            });
        });
        
        datasets.push({
            label: 'Upper Band',
            data: upperBandData,
            borderColor: 'rgba(74, 222, 128, 0.3)',
            backgroundColor: 'transparent',
            borderWidth: 1,
            borderDash: [2, 2],
            pointRadius: 0,
            fill: false
        });
        
        // Lower confidence band
        const lowerBandData = [{
            x: lastHistoricalDate,
            y: lastHistoricalPrice
        }];
        
        data.predictions.dates.forEach((date, i) => {
            lowerBandData.push({
                x: date,
                y: data.predictions.prices[i].lower
            });
        });
        
        datasets.push({
            label: 'Lower Band',
            data: lowerBandData,
            borderColor: 'rgba(74, 222, 128, 0.3)',
            backgroundColor: 'rgba(74, 222, 128, 0.05)',
            borderWidth: 1,
            borderDash: [2, 2],
            pointRadius: 0,
            fill: '+1'
        });
    }
    
    // Create chart with proper configuration
    charts[symbol] = new Chart(ctx, {
        type: 'line',
        data: {
            datasets: datasets
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                mode: 'index',
                intersect: false,
            },
            plugins: {
                title: {
                    display: true,
                    text: `${symbol} - Historical & Predicted Prices`,
                    color: '#e0e0e0',
                    font: {
                        size: 16
                    }
                },
                legend: {
                    display: true,
                    position: 'top',
                    labels: {
                        color: '#e0e0e0'
                    }
                },
                tooltip: {
                    mode: 'index',
                    intersect: false,
                    callbacks: {
                        title: function(tooltipItems) {
                            // Get the x value (date) from the data point
                            if (tooltipItems.length > 0) {
                                return tooltipItems[0].raw.x;
                            }
                            return '';
                        },
                        label: function(context) {
                            let label = context.dataset.label || '';
                            if (label) {
                                label += ': ';
                            }
                            if (context.raw && context.raw.y !== null) {
                                label += formatCurrency(context.raw.y);
                            }
                            return label;
                        }
                    }
                }
            },
            scales: {
                x: {
                    type: 'time',
                    time: {
                        parser: 'yyyy-MM-dd',
                        tooltipFormat: 'MMM dd, yyyy',
                        displayFormats: {
                            day: 'MMM dd',
                            month: 'MMM yyyy'
                        }
                    },
                    grid: {
                        color: 'rgba(255, 255, 255, 0.1)'
                    },
                    ticks: {
                        color: '#a0a0a0',
                        maxRotation: 45,
                        minRotation: 45
                    }
                },
                y: {
                    position: 'right',
                    grid: {
                        color: 'rgba(255, 255, 255, 0.1)'
                    },
                    ticks: {
                        color: '#a0a0a0',
                        callback: function(value) {
                            return '$' + value.toFixed(0);
                        }
                    }
                }
            }
        }
    });
}