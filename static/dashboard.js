// Chart instances
let monthlySpendingChart, categorySpendingChart, paymentMethodChart, merchantTypeChart, dailySpendingChart, categoryMonthlyChart, treemapChart;

// Global Chart Defaults
Chart.defaults.font.family = "'Nunito', 'Segoe UI', 'Helvetica Neue', Arial, sans-serif";
Chart.defaults.color = '#858796';
Chart.defaults.scale.grid.color = "rgba(0, 0, 0, 0.05)";
Chart.defaults.plugins.tooltip.backgroundColor = "rgba(255, 255, 255, 0.95)";
Chart.defaults.plugins.tooltip.titleColor = "#2d3748";
Chart.defaults.plugins.tooltip.bodyColor = "#2d3748";
Chart.defaults.plugins.tooltip.borderColor = "#e3e6f0";
Chart.defaults.plugins.tooltip.borderWidth = 1;
Chart.defaults.plugins.tooltip.padding = 10;
Chart.defaults.plugins.tooltip.displayColors = true;
Chart.defaults.plugins.tooltip.cornerRadius = 6;
Chart.defaults.plugins.legend.labels.usePointStyle = true;
Chart.defaults.plugins.legend.labels.padding = 20;

// Function to update chart colors based on theme
function updateChartColors() {
    const isDarkMode = document.documentElement.getAttribute('data-theme') === 'dark';
    
    Chart.defaults.color = isDarkMode ? '#a0aec0' : '#858796';
    Chart.defaults.scale.grid.color = isDarkMode ? "rgba(255, 255, 255, 0.1)" : "rgba(0, 0, 0, 0.05)";
    Chart.defaults.plugins.tooltip.backgroundColor = isDarkMode ? "rgba(45, 55, 72, 0.95)" : "rgba(255, 255, 255, 0.95)";
    Chart.defaults.plugins.tooltip.titleColor = isDarkMode ? "#f7fafc" : "#2d3748";
    Chart.defaults.plugins.tooltip.bodyColor = isDarkMode ? "#f7fafc" : "#2d3748";
    Chart.defaults.plugins.tooltip.borderColor = isDarkMode ? "#4a5568" : "#e3e6f0";
}

// Color Palette
const colors = [
    '#4e73df', '#1cc88a', '#36b9cc', '#f6c23e', '#e74a3b',
    '#858796', '#5a5c69', '#f8f9fa', '#2e59d9', '#17a673'
];

// Format currency
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR',
        minimumFractionDigits: 0,
        maximumFractionDigits: 0
    }).format(amount);
}

// Load dashboard data
async function loadDashboardData() {
    try {
        await loadStatistics();
        await Promise.all([
            loadMonthlySpending(),
            loadSpendingByCategory(),
            loadPaymentMethodDistribution(),
            loadMerchantTypeDistribution(),
            loadDailySpendingPattern(),
            loadCategoryWiseMonthlySpending(),
            loadTreemap()
        ]);
    } catch (error) {
        console.error('Error loading dashboard data:', error);
    }
}

// Load statistics
async function loadStatistics() {
    try {
        const response = await fetch('/api/dashboard_stats');
        const result = await response.json();

        if (result.success) {
            animateValue("totalTransactions", 0, result.total_transactions, 2000);
            animateValue("totalSpent", 0, result.total_spent, 2000, formatCurrency);
            animateValue("categoriesCount", 0, result.categories_count, 2000);
            animateValue("paymentMethods", 0, result.payment_methods_count, 2000);
        }
    } catch (error) {
        console.error('Error loading statistics:', error);
    }
}

function animateValue(id, start, end, duration, formatter = null) {
    if (start === end) return;
    const range = end - start;
    let current = start;
    const increment = end > start ? 1 : -1;
    const stepTime = Math.abs(Math.floor(duration / range));

    // Ensure stepTime is at least 10ms to avoid performance issues with large ranges
    const safeStepTime = Math.max(stepTime, 10);
    // Recalculate increment based on safeStepTime if needed
    const safeIncrement = safeStepTime > stepTime ? Math.ceil(range / (duration / safeStepTime)) : increment;

    const obj = document.getElementById(id);
    const timer = setInterval(function () {
        current += safeIncrement;
        if ((safeIncrement > 0 && current >= end) || (safeIncrement < 0 && current <= end)) {
            current = end;
            clearInterval(timer);
        }
        obj.innerHTML = formatter ? formatter(current) : current;
    }, safeStepTime);
}

// Load monthly spending data (Area Chart)
async function loadMonthlySpending() {
    const response = await fetch('/api/monthly_spending');
    const result = await response.json();

    let months = [];
    let amounts = [];

    if (result.success && Array.isArray(result.data) && result.data.length > 0) {
        months = result.data.map(item => item.month);
        amounts = result.data.map(item => item.total_amount);
    }

    if (monthlySpendingChart) monthlySpendingChart.destroy();
    const ctx = document.getElementById('monthlySpendingChart').getContext('2d');

    // Create gradient
    const gradient = ctx.createLinearGradient(0, 0, 0, 400);
    gradient.addColorStop(0, 'rgba(78, 115, 223, 0.5)'); // Primary color
    gradient.addColorStop(1, 'rgba(78, 115, 223, 0.05)');

    monthlySpendingChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: months,
            datasets: [{
                label: 'Total Spent',
                data: amounts,
                backgroundColor: gradient,
                borderColor: '#4e73df',
                pointBackgroundColor: '#4e73df',
                pointBorderColor: '#fff',
                pointHoverBackgroundColor: '#fff',
                pointHoverBorderColor: '#4e73df',
                fill: true,
                tension: 0.4,
                borderWidth: 3
            }]
        },
        options: {
            maintainAspectRatio: false,
            scales: {
                x: { grid: { display: false } },
                y: {
                    ticks: { callback: function (value) { return formatCurrency(value); } },
                    grid: { borderDash: [2] }
                }
            },
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function (context) { return 'Spent: ' + formatCurrency(context.parsed.y); }
                    }
                }
            }
        }
    });
}

// Load spending by category data (Donut Chart)
async function loadSpendingByCategory() {
    const response = await fetch('/api/spending_by_category');
    const result = await response.json();

    if (result.success) {
        const data = result.data;
        const categories = data.map(item => item.category);
        const amounts = data.map(item => item.total_amount);

        if (categorySpendingChart) categorySpendingChart.destroy();

        const ctx = document.getElementById('categorySpendingChart').getContext('2d');
        categorySpendingChart = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: categories,
                datasets: [{
                    data: amounts,
                    backgroundColor: colors,
                    hoverBackgroundColor: colors,
                    hoverBorderColor: "rgba(234, 236, 244, 1)",
                    borderWidth: 2
                }]
            },
            options: {
                maintainAspectRatio: false,
                cutout: '70%',
                plugins: {
                    legend: { position: 'bottom' },
                    tooltip: {
                        callbacks: {
                            label: function (context) {
                                const label = context.label || '';
                                const value = context.parsed;
                                const total = context.chart._metasets[context.datasetIndex].total;
                                const percentage = ((value / total) * 100).toFixed(1) + '%';
                                return label + ': ' + formatCurrency(value) + ' (' + percentage + ')';
                            }
                        }
                    }
                }
            }
        });
    }
}

// Load payment method distribution (Radar Chart)
async function loadPaymentMethodDistribution() {
    const response = await fetch('/api/payment_method_distribution');
    const result = await response.json();

    if (result.success) {
        const data = result.data;
        const methods = data.map(item => item.payment_method);
        const counts = data.map(item => item.count);

        if (paymentMethodChart) paymentMethodChart.destroy();

        const ctx = document.getElementById('paymentMethodChart').getContext('2d');
        paymentMethodChart = new Chart(ctx, {
            type: 'radar',
            data: {
                labels: methods,
                datasets: [{
                    label: 'Transactions',
                    data: counts,
                    backgroundColor: 'rgba(28, 200, 138, 0.2)',
                    borderColor: '#1cc88a',
                    pointBackgroundColor: '#1cc88a',
                    pointBorderColor: '#fff',
                    pointHoverBackgroundColor: '#fff',
                    pointHoverBorderColor: '#1cc88a',
                    fill: true
                }]
            },
            options: {
                maintainAspectRatio: false,
                scales: {
                    r: {
                        angleLines: { display: false },
                        suggestedMin: 0
                    }
                },
                plugins: {
                    legend: { display: false }
                }
            }
        });
    }
}

// Load merchant type distribution (Polar Area)
async function loadMerchantTypeDistribution() {
    const response = await fetch('/api/merchant_type_distribution');
    const result = await response.json();

    if (result.success) {
        const data = result.data;
        const types = data.map(item => item.merchant_type);
        const counts = data.map(item => item.count);

        if (merchantTypeChart) merchantTypeChart.destroy();

        const ctx = document.getElementById('merchantTypeChart').getContext('2d');
        merchantTypeChart = new Chart(ctx, {
            type: 'polarArea',
            data: {
                labels: types,
                datasets: [{
                    data: counts,
                    backgroundColor: colors,
                    borderWidth: 1
                }]
            },
            options: {
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'right' }
                },
                scales: {
                    r: { ticks: { display: false } }
                }
            }
        });
    }
}

// Load daily spending pattern (Bar Chart)
async function loadDailySpendingPattern() {
    const response = await fetch('/api/daily_spending_pattern');
    const result = await response.json();

    if (result.success) {
        const data = result.data;
        const dates = data.map(item => item.date);
        const amounts = data.map(item => item.total_amount);

        if (dailySpendingChart) dailySpendingChart.destroy();

        const ctx = document.getElementById('dailySpendingChart').getContext('2d');
        dailySpendingChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: dates,
                datasets: [{
                    label: 'Daily Spending',
                    data: amounts,
                    backgroundColor: '#4e73df',
                    hoverBackgroundColor: '#2e59d9',
                    borderRadius: 5
                }]
            },
            options: {
                maintainAspectRatio: false,
                scales: {
                    x: { grid: { display: false } },
                    y: {
                        ticks: { callback: function (value) { return formatCurrency(value); } },
                        grid: { borderDash: [2] }
                    }
                },
                plugins: {
                    legend: { display: false }
                }
            }
        });
    }
}

// Load category-wise monthly spending (Stacked Bar)
async function loadCategoryWiseMonthlySpending() {
    const response = await fetch('/api/category_wise_monthly_spending');
    const result = await response.json();

    if (result.success && Array.isArray(result.data) && result.data.length > 0) {
        const data = result.data;

        // Process data for stacked bar
        const categories = [...new Set(data.map(item => item.category))];
        const months = [...new Set(data.map(item => item.month))].sort();

        const datasets = categories.map((category, index) => {
            return {
                label: category,
                data: months.map(month => {
                    const record = data.find(item => item.category === category && item.month === month);
                    return record ? record.total_amount : 0;
                }),
                backgroundColor: colors[index % colors.length],
                stack: 'Stack 0'
            };
        });

        if (categoryMonthlyChart) categoryMonthlyChart.destroy();

        const ctx = document.getElementById('categoryMonthlyChart').getContext('2d');
        categoryMonthlyChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: months,
                datasets: datasets
            },
            options: {
                maintainAspectRatio: false,
                scales: {
                    x: { stacked: true, grid: { display: false } },
                    y: {
                        stacked: true,
                        ticks: { callback: function (value) { return formatCurrency(value); } }
                    }
                },
                plugins: {
                    tooltip: {
                        mode: 'index',
                        intersect: false,
                        callbacks: {
                            label: function (context) {
                                return context.dataset.label + ': ' + formatCurrency(context.parsed.y);
                            }
                        }
                    }
                }
            }
        });
    }
}

// Load Treemap
async function loadTreemap() {
    const response = await fetch('/api/spending_by_category');
    const result = await response.json();

    if (result.success) {
        const data = result.data.map(item => ({
            category: item.category,
            value: item.total_amount
        }));

        if (treemapChart) treemapChart.destroy();

        const ctx = document.getElementById('treemapChart').getContext('2d');
        treemapChart = new Chart(ctx, {
            type: 'treemap',
            data: {
                datasets: [{
                    tree: data,
                    key: 'value',
                    groups: ['category'],
                    backgroundColor: (ctx) => {
                        if (ctx.type !== 'data') return 'transparent';
                        return colors[ctx.dataIndex % colors.length];
                    },
                    labels: {
                        display: true,
                        formatter: (ctx) => {
                            return ctx.raw.g + '\n' + formatCurrency(ctx.raw.v);
                        },
                        color: 'white',
                        font: {
                            weight: 'bold',
                            size: 14
                        }
                    }
                }]
            },
            options: {
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        callbacks: {
                            title: (items) => items[0].raw.g,
                            label: (item) => formatCurrency(item.raw.v)
                        }
                    }
                }
            }
        });
    }
}

// Theme observer to update charts when theme changes
const themeObserver = new MutationObserver(function(mutations) {
    mutations.forEach(function(mutation) {
        if (mutation.type === 'attributes' && mutation.attributeName === 'data-theme') {
            // Update chart colors when theme changes
            updateChartColors();
            // Reload dashboard data to redraw charts with new colors
            loadDashboardData();
        }
    });
});

// Observe theme changes
themeObserver.observe(document.documentElement, {
    attributes: true,
    attributeFilter: ['data-theme']
});

// Initial load
document.addEventListener('DOMContentLoaded', function() {
    // Initialize chart colors based on current theme
    updateChartColors();
    // Load dashboard data
    loadDashboardData();
});
