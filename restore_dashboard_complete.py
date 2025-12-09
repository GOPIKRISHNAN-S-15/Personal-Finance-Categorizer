"""
Create the JavaScript part of dashboard.html with LINE CHART (not stacked area) for Category-wise Monthly Spending
"""

javascript_code = '''        // Chart instances
        let monthlySpendingChart, categorySpendingChart, paymentMethodChart, merchantTypeChart, dailySpendingChart, categoryMonthlyChart;

        // Format currency
        function formatCurrency(amount) {
            const formatted = parseFloat(amount).toFixed(2);
            const parts = formatted.split('.');
            let integerPart = parts[0];
            const decimalPart = parts[1];
            
            if (integerPart.length > 3) {
                const lastThree = integerPart.slice(-3);
                const otherNumbers = integerPart.slice(0, -3);
                integerPart = otherNumbers.replace(/\\B(?=(\\d{2})+(?!\\d))/g, ",") + "," + lastThree;
            }
            
            return '₹' + integerPart + '.' + decimalPart;
        }

        // Format number
        function formatNumber(num) {
            if (num >= 1000000) {
                return (num / 1000000).toFixed(1) + 'M';
            }
            if (num >= 1000) {
                return (num / 1000).toFixed(1) + 'K';
            }
            return num.toString();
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
                    loadCategoryWiseMonthlySpending()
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
                    document.getElementById('totalTransactions').textContent = result.total_transactions.toLocaleString();
                    document.getElementById('totalSpent').textContent = formatCurrency(result.total_spent);
                    document.getElementById('categoriesCount').textContent = result.categories_count;
                    document.getElementById('paymentMethods').textContent = result.payment_methods_count;
                }
            } catch (error) {
                console.error('Error loading statistics:', error);
            }
        }

        // Load monthly spending data
        async function loadMonthlySpending() {
            const response = await fetch('/api/monthly_spending');
            const result = await response.json();

            let months = [];
            let amounts = [];

            if (result.success && Array.isArray(result.data) && result.data.length > 0) {
                months = result.data.map(item => item.month);
                amounts = result.data.map(item => item.total_amount);
            } else {
                try {
                    const dailyResp = await fetch('/api/daily_spending_pattern');
                    const dailyRes = await dailyResp.json();
                    if (dailyRes.success && Array.isArray(dailyRes.data) && dailyRes.data.length > 0) {
                        const monthMap = {};
                        dailyRes.data.forEach(item => {
                            const dateStr = item.date;
                            let d = new Date(dateStr);
                            if (isNaN(d.getTime())) {
                                d = new Date(dateStr.replace(/-/g, '/'));
                            }
                            if (!isNaN(d.getTime())) {
                                const ym = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0');
                                monthMap[ym] = (monthMap[ym] || 0) + (item.total_amount || 0);
                            }
                        });
                        months = Object.keys(monthMap).sort();
                        amounts = months.map(m => monthMap[m]);
                    }
                } catch (e) {
                    console.error('Fallback monthly aggregation failed:', e);
                }
            }

            if (monthlySpendingChart) monthlySpendingChart.destroy();
            const ctx = document.getElementById('monthlySpendingChart').getContext('2d');
            monthlySpendingChart = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: months,
                    datasets: [{
                        label: 'Total Amount',
                        data: amounts,
                        borderColor: '#2575fc',
                        backgroundColor: 'rgba(37, 117, 252, 0.1)',
                        borderWidth: 3,
                        pointBackgroundColor: '#2575fc',
                        pointRadius: 4,
                        pointHoverRadius: 6,
                        fill: true,
                        tension: 0.3
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { display: false },
                        tooltip: {
                            callbacks: { label: function(context) { return formatCurrency(context.parsed.y); } }
                        }
                    },
                    scales: {
                        y: { beginAtZero: true, grid: { color: 'rgba(0, 0, 0, 0.05)' }, ticks: { callback: function(v){return formatCurrency(v);} } },
                        x: { grid: { display: false } }
                    }
                }
            });
        }

        // Load spending by category data
        async function loadSpendingByCategory() {
            const response = await fetch('/api/spending_by_category');
            const result = await response.json();
            
            if (result.success) {
                const data = result.data;
                const categories = data.map(item => item.category);
                const amounts = data.map(item => item.total_amount);
                
                if (categorySpendingChart) {
                    categorySpendingChart.destroy();
                }
                
                const ctx = document.getElementById('categorySpendingChart').getContext('2d');
                categorySpendingChart = new Chart(ctx, {
                    type: 'bar',
                    data: {
                        labels: categories,
                        datasets: [{
                            label: 'Amount',
                            data: amounts,
                            backgroundColor: [
                                '#2575fc', '#6a11cb', '#20bf6b', '#f7b731', '#eb3b5a',
                                '#3867d6', '#8854d0', '#4b6584', '#a55eea', '#2d98da'
                            ],
                            borderWidth: 0,
                            borderRadius: 4
                        }]
                    },
                    options: {
                        indexAxis: 'y',
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: {
                                display: false
                            },
                            tooltip: {
                                callbacks: {
                                    label: function(context) {
                                        return formatCurrency(context.parsed.x);
                                    }
                                }
                            }
                        },
                        scales: {
                            x: {
                                beginAtZero: true,
                                grid: {
                                    color: 'rgba(0, 0, 0, 0.05)'
                                },
                                ticks: {
                                    callback: function(value) {
                                        return formatCurrency(value);
                                    }
                                }
                            },
                            y: {
                                grid: {
                                    display: false
                                }
                            }
                        }
                    }
                });
                
                document.getElementById('categoriesCount').textContent = categories.length;
            }
        }

        // Load payment method distribution
        async function loadPaymentMethodDistribution() {
            const response = await fetch('/api/payment_method_distribution');
            const result = await response.json();
            
            if (result.success) {
                const data = result.data;
                const methods = data.map(item => item.payment_method);
                const counts = data.map(item => item.count);
                
                if (paymentMethodChart) {
                    paymentMethodChart.destroy();
                }
                
                const ctx = document.getElementById('paymentMethodChart').getContext('2d');
                paymentMethodChart = new Chart(ctx, {
                    type: 'pie',
                    data: {
                        labels: methods,
                        datasets: [{
                            data: counts,
                            backgroundColor: [
                                '#2575fc', '#6a11cb', '#20bf6b', '#f7b731', '#eb3b5a',
                                '#3867d6', '#8854d0', '#4b6584', '#a55eea', '#2d98da'
                            ],
                            borderWidth: 0
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: {
                                position: 'right'
                            },
                            tooltip: {
                                callbacks: {
                                    label: function(context) {
                                        const total = counts.reduce((a, b) => a + b, 0);
                                        const percentage = ((context.parsed * 100) / total).toFixed(1);
                                        return `${context.label}: ${context.parsed} (${percentage}%)`;
                                    }
                                }
                            }
                        }
                    }
                });
                
                document.getElementById('paymentMethods').textContent = methods.length;
            }
        }

        // Load merchant type distribution
        async function loadMerchantTypeDistribution() {
            const response = await fetch('/api/merchant_type_distribution');
            const result = await response.json();
            
            if (result.success) {
                const data = result.data;
                const types = data.map(item => item.merchant_type);
                const counts = data.map(item => item.count);
                
                if (merchantTypeChart) {
                    merchantTypeChart.destroy();
                }
                
                const ctx = document.getElementById('merchantTypeChart').getContext('2d');
                merchantTypeChart = new Chart(ctx, {
                    type: 'doughnut',
                    data: {
                        labels: types,
                        datasets: [{
                            data: counts,
                            backgroundColor: [
                                '#2575fc', '#6a11cb', '#20bf6b', '#f7b731', '#eb3b5a',
                                '#3867d6', '#8854d0', '#4b6584', '#a55eea', '#2d98da'
                            ],
                            borderWidth: 0
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: {
                                position: 'right'
                            },
                            tooltip: {
                                callbacks: {
                                    label: function(context) {
                                        const total = counts.reduce((a, b) => a + b, 0);
                                        const percentage = ((context.parsed * 100) / total).toFixed(1);
                                        return `${context.label}: ${context.parsed} (${percentage}%)`;
                                    }
                                }
                            }
                        },
                        cutout: '60%'
                    }
                });
            }
        }

        // Load daily spending pattern
        async function loadDailySpendingPattern() {
            const response = await fetch('/api/daily_spending_pattern');
            const result = await response.json();
            
            if (result.success) {
                const data = result.data;
                const dates = data.map(item => item.date);
                const amounts = data.map(item => item.total_amount);
                
                if (dailySpendingChart) {
                    dailySpendingChart.destroy();
                }
                
                const ctx = document.getElementById('dailySpendingChart').getContext('2d');
                dailySpendingChart = new Chart(ctx, {
                    type: 'line',
                    data: {
                        labels: dates,
                        datasets: [{
                            label: 'Daily Spending',
                            data: amounts,
                            borderColor: '#20bf6b',
                            backgroundColor: 'rgba(32, 191, 107, 0.1)',
                            borderWidth: 2,
                            pointBackgroundColor: '#20bf6b',
                            pointRadius: 2,
                            pointHoverRadius: 4,
                            fill: true,
                            tension: 0.3
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: {
                                display: false
                            },
                            tooltip: {
                                callbacks: {
                                    label: function(context) {
                                        return formatCurrency(context.parsed.y);
                                    }
                                }
                            }
                        },
                        scales: {
                            y: {
                                beginAtZero: true,
                                grid: {
                                    color: 'rgba(0, 0, 0, 0.05)'
                                },
                                ticks: {
                                    callback: function(value) {
                                        return formatCurrency(value);
                                    }
                                }
                            },
                            x: {
                                grid: {
                                    display: false
                                },
                                ticks: {
                                    maxRotation: 45,
                                    minRotation: 45
                                }
                            }
                        }
                    }
                });
            }
        }

        // Load category-wise monthly spending - LINE CHART (not stacked area)
        async function loadCategoryWiseMonthlySpending() {
            const response = await fetch('/api/category_wise_monthly_spending');
            const result = await response.json();
            
            if (result.success && Array.isArray(result.data) && result.data.length > 0) {
                const data = result.data;

                // Group data by category
                const categories = {};
                data.forEach(item => {
                    if (!categories[item.category]) {
                        categories[item.category] = [];
                    }
                    categories[item.category].push({
                        month: item.month,
                        amount: item.total_amount
                    });
                });

                // Get all unique months
                const allMonths = [...new Set(data.map(item => item.month))].sort();

                // Prepare datasets
                const datasets = Object.keys(categories).map((category, index) => {
                    const colorPalette = [
                        '#2575fc', '#6a11cb', '#20bf6b', '#f7b731', '#eb3b5a',
                        '#3867d6', '#8854d0', '#4b6584', '#a55eea', '#2d98da'
                    ];
                    const color = colorPalette[index % colorPalette.length];

                    const amounts = allMonths.map(month => {
                        const item = categories[category].find(d => d.month === month);
                        return item ? item.amount : 0;
                    });

                    return {
                        label: category,
                        data: amounts,
                        borderColor: color,
                        backgroundColor: color,
                        borderWidth: 2
                    };
                });

                if (categoryMonthlyChart) categoryMonthlyChart.destroy();

                const ctx = document.getElementById('categoryMonthlyChart').getContext('2d');
                // LINE CHART (not stacked area) for better trend comparison
                categoryMonthlyChart = new Chart(ctx, {
                    type: 'line',
                    data: {
                        labels: allMonths,
                        datasets: datasets.map(ds => ({
                            ...ds,
                            fill: false,  // LINE CHART - no fill
                            tension: 0.4,
                            borderWidth: 2,
                            pointRadius: 3,
                            pointHoverRadius: 5
                        }))
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: {
                                position: 'top',
                                labels: { usePointStyle: true }
                            },
                            tooltip: {
                                mode: 'index',
                                intersect: false,
                                callbacks: { label: function(context) { return `${context.dataset.label}: ${formatCurrency(context.parsed.y)}`; } }
                            }
                        },
                        interaction: { mode: 'nearest', axis: 'x', intersect: false },
                        scales: {
                            x: { grid: { display: false } },  // No stacking
                            y: { beginAtZero: true, grid: { color: 'rgba(0, 0, 0, 0.05)' }, ticks: { callback: function(v){return formatCurrency(v);} } }  // No stacking
                        }
                    }
                });
                return;
            }

            // Fallback to spending_by_category
            try {
                const catResp = await fetch('/api/spending_by_category');
                const catRes = await catResp.json();
                if (catRes.success && Array.isArray(catRes.data) && catRes.data.length > 0) {
                    const categories = catRes.data.map(i => i.category);
                    const amounts = catRes.data.map(i => i.total_amount);

                    if (categoryMonthlyChart) categoryMonthlyChart.destroy();
                    const ctx2 = document.getElementById('categoryMonthlyChart').getContext('2d');
                    categoryMonthlyChart = new Chart(ctx2, {
                        type: 'bar',
                        data: {
                            labels: categories,
                            datasets: [{ label: 'Total Amount', data: amounts, backgroundColor: '#2575fc' }]
                        },
                        options: {
                            responsive: true,
                            maintainAspectRatio: false,
                            plugins: { legend: { display: false }, tooltip: { callbacks: { label: function(c){ return formatCurrency(c.parsed.y || c.parsed); } } } },
                            scales: { y: { beginAtZero: true, ticks: { callback: function(v){return formatCurrency(v);} } }, x: { grid: { display: false } } }
                        }
                    });
                    return;
                }
            } catch (e) {
                console.error('Fallback category monthly failed:', e);
            }

            // Empty chart placeholder
            if (categoryMonthlyChart) categoryMonthlyChart.destroy();
            const ctxEmpty = document.getElementById('categoryMonthlyChart').getContext('2d');
            categoryMonthlyChart = new Chart(ctxEmpty, { type: 'line', data: { labels: [], datasets: [] }, options: { responsive: true, maintainAspectRatio: false } });
        }

        // Initialize dashboard
        document.addEventListener('DOMContentLoaded', function() {
            loadDashboardData();
        });

        // Refresh function
        function refreshDashboard() {
            loadDashboardData();
        }

        // Keyboard shortcut
        document.addEventListener('keydown', function(event) {
            if (event.keyCode === 116 || (event.ctrlKey && event.keyCode === 82)) {
                event.preventDefault();
                refreshDashboard();
            }
        });
    </script>
</body>
</html>'''

# Write the JavaScript part
with open('templates/dashboard_part2.html', 'w', encoding='utf-8') as f:
    f.write(javascript_code)

print("Part 2 (JavaScript) written successfully")
print(f"Length: {len(javascript_code)} characters")

# Now combine both parts
with open('templates/dashboard_part1.html', 'r', encoding='utf-8') as f:
    part1 = f.read()

complete_html = part1 + javascript_code

# Write the complete file
with open('templates/dashboard.html', 'w', encoding='utf-8') as f:
    f.write(complete_html)

print(f"\nComplete dashboard.html created!")
print(f"Total length: {len(complete_html)} characters")
print(f"Total lines: {complete_html.count(chr(10)) + 1}")
