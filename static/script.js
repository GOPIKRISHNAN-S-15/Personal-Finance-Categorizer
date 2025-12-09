let cpuChart = null;

// Enhanced CPU Chart with animations
let cpuHistory = [];
const MAX_CPU_POINTS = 20;

async function fetchCpu() {
  try {
    const res = await fetch('/api/cpu');
    const data = await res.json();
    
    if (!data.success) {
      console.warn('CPU API returned error:', data.error);
      return;
    }
    
    // Add current reading to history
    cpuHistory.push({
      timestamp: data.timestamp,
      cpu_percent: data.cpu_percent,
      memory_percent: data.memory_percent
    });
    
    // Keep only last MAX_CPU_POINTS readings
    if (cpuHistory.length > MAX_CPU_POINTS) {
      cpuHistory.shift();
    }
    
    const timestamps = cpuHistory.map(r => {
      const date = new Date(r.timestamp);
      return date.toLocaleTimeString();
    });
    const values = cpuHistory.map(r => r.cpu_percent);
    
    if (!cpuChart) {
      const ctx = document.getElementById('cpuChart').getContext('2d');
      const gradient = ctx.createLinearGradient(0, 0, 0, 400);
      gradient.addColorStop(0, 'rgba(102,126,234,0.6)');
      gradient.addColorStop(1, 'rgba(118,75,162,0.1)');
      
      cpuChart = new Chart(ctx, {
        type: 'line',
        data: {
          labels: timestamps,
          datasets: [{
            label: 'CPU Utilization %',
            data: values,
            borderColor: 'rgb(102,126,234)',
            backgroundColor: gradient,
            borderWidth: 2,
            fill: true,
            tension: 0.3,
            pointRadius: 3,
            pointBackgroundColor: 'rgb(118,75,162)',
            pointBorderColor: 'white',
            pointHoverRadius: 6
          }]
        },
        options: {
          responsive: true,
          animation: {
            duration: 750,
            easing: 'easeInOutQuart'
          },
          scales: {
            x: {
              grid: {
                display: false
              },
              ticks: {
                maxRotation: 0,
                maxTicksLimit: 5
              }
            },
            y: {
              beginAtZero: true,
              grid: {
                color: 'rgba(0,0,0,0.05)'
              }
            }
          },
          plugins: {
            legend: {
              labels: {
                font: {
                  family: "'Poppins', sans-serif"
                }
              }
            }
          }
        }
      });
    } else {
      cpuChart.data.labels = timestamps;
      cpuChart.data.datasets[0].data = values;
      cpuChart.update('active');
    }
    
    // Update CPU percentage display if element exists
    const cpuDisplay = document.getElementById('current-cpu');
    if (cpuDisplay) {
      cpuDisplay.textContent = `${data.cpu_percent.toFixed(1)}%`;
    }
    
    const memoryDisplay = document.getElementById('current-memory');
    if (memoryDisplay) {
      memoryDisplay.textContent = `${data.memory_percent.toFixed(1)}%`;
    }
  } catch (e) {
    console.warn('CPU fetch failed:', e);
  }
}

// Enhanced predictions table with animations
async function fetchPredictions() {
  try {
    const res = await fetch('/api/predictions');
    const data = await res.json();
    
    if (!data.success) {
      console.warn('Predictions API returned error:', data.error);
      return;
    }
    
    const tbody = document.querySelector('#predictions-table tbody');
    if (!tbody) return;
    
    // Remove old rows with fade-out
    const oldRows = tbody.querySelectorAll('tr');
    oldRows.forEach(row => {
      row.style.opacity = '0';
      row.style.transform = 'translateX(20px)';
    });
    
    setTimeout(() => {
      tbody.innerHTML = '';
      
      const predictions = data.predictions || [];
      
      // Add new rows with fade-in
      predictions.forEach((row, index) => {
        const tr = document.createElement('tr');
        tr.style.opacity = '0';
        tr.style.transform = 'translateX(-20px)';
        tr.style.transition = 'all 0.3s ease';
        tr.style.transitionDelay = `${index * 0.1}s`;
        
        const probability = (row.probability || 0).toFixed(2);
        const probColor = probability > 0.7 ? 'text-success' : probability > 0.4 ? 'text-warning' : 'text-danger';
        
        tr.innerHTML = `
          <td><i class="fas fa-receipt me-2"></i>${row.description || ''}</td>
          <td>$${row.amount ? row.amount.toFixed(2) : ''}</td>
          <td>${row.predicted_label || ''}</td>
          <td class="${probColor}">${probability}</td>
        `;
        
        tbody.appendChild(tr);
        
        // Trigger animation
        setTimeout(() => {
          tr.style.opacity = '1';
          tr.style.transform = 'translateX(0)';
        }, 50);
      });
    }, 300);
  } catch (e) {
    console.warn('Predictions fetch failed:', e);
  }
}

// Add transaction form handling
document.getElementById('transactionForm')?.addEventListener('submit', async (e) => {
  e.preventDefault();
  const description = document.getElementById('transactionDescription').value;
  const amount = document.getElementById('transactionAmount').value;
  
  try {
    const response = await fetch('/api/predict', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ description, amount }),
    });
    
    if (response.ok) {
      // Show success message
      const alert = document.createElement('div');
      alert.className = 'alert alert-success fade-in mt-3';
      alert.innerHTML = '<i class="fas fa-check-circle me-2"></i>Transaction added successfully!';
      e.target.appendChild(alert);
      
      // Clear form
      e.target.reset();
      
      // Remove alert after 3 seconds
      setTimeout(() => {
        alert.style.opacity = '0';
        setTimeout(() => alert.remove(), 300);
      }, 3000);
      
      // Refresh predictions
      fetchPredictions();
      
      // Notify charts page to refresh (if open)
      window.dispatchEvent(new CustomEvent('transactionAdded'));
    }
  } catch (error) {
    console.error('Error adding transaction:', error);
  }
});

// Navigation interactivity
document.addEventListener('DOMContentLoaded', function() {
    // Add hover animation to nav links
    const navLinks = document.querySelectorAll('.nav-link');
    navLinks.forEach(link => {
        link.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-2px)';
        });
        link.addEventListener('mouseleave', function() {
            if (!this.classList.contains('active')) {
                this.style.transform = 'translateY(0)';
            }
        });
    });

    // Add active class based on current page
    const currentPath = window.location.pathname;
    navLinks.forEach(link => {
        if (link.getAttribute('href') === currentPath) {
            link.classList.add('active');
        }
    });
});

// Theme switching functionality
function initTheme() {
    const savedTheme = localStorage.getItem('theme') || 'light';
    document.documentElement.setAttribute('data-theme', savedTheme);
    updateThemeIcon(savedTheme);
}

function toggleTheme() {
    const currentTheme = document.documentElement.getAttribute('data-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
    updateThemeIcon(newTheme);
    
    // Update charts when theme changes
    updateChartTheme(newTheme);
}

function updateThemeIcon(theme) {
    const themeIcon = document.querySelector('#themeToggle i');
    if (themeIcon) {
        if (theme === 'dark') {
            themeIcon.classList.remove('fa-moon');
            themeIcon.classList.add('fa-sun');
        } else {
            themeIcon.classList.remove('fa-sun');
            themeIcon.classList.add('fa-moon');
        }
    }
}

// Update Chart Colors based on Theme
function updateChartTheme(theme) {
    const textColor = theme === 'dark' ? '#a0aec0' : '#858796';
    const gridColor = theme === 'dark' ? 'rgba(255, 255, 255, 0.1)' : 'rgba(0, 0, 0, 0.05)';
    const tooltipBgColor = theme === 'dark' ? 'rgba(45, 55, 72, 0.95)' : 'rgba(255, 255, 255, 0.95)';
    const tooltipTextColor = theme === 'dark' ? '#f7fafc' : '#2d3748';
    const tooltipBorderColor = theme === 'dark' ? '#4a5568' : '#e3e6f0';
    
    Chart.defaults.color = textColor;
    Chart.defaults.borderColor = gridColor;
    Chart.defaults.plugins.tooltip.backgroundColor = tooltipBgColor;
    Chart.defaults.plugins.tooltip.titleColor = tooltipTextColor;
    Chart.defaults.plugins.tooltip.bodyColor = tooltipTextColor;
    Chart.defaults.plugins.tooltip.borderColor = tooltipBorderColor;
    
    const charts = [
        monthlySpendingChart, 
        categorySpendingChart, 
        paymentMethodChart, 
        merchantTypeChart, 
        dailySpendingChart, 
        categoryMonthlyChart,
        cpuChart
    ];
    
    charts.forEach(chart => {
        if (chart) {
            chart.options.scales.x.grid.color = gridColor;
            chart.options.scales.y.grid.color = gridColor;
            chart.options.scales.x.ticks.color = textColor;
            chart.options.scales.y.ticks.color = textColor;
            chart.options.plugins.legend.labels.color = textColor;
            chart.options.plugins.tooltip.backgroundColor = tooltipBgColor;
            chart.options.plugins.tooltip.titleColor = tooltipTextColor;
            chart.options.plugins.tooltip.bodyColor = tooltipTextColor;
            chart.options.plugins.tooltip.borderColor = tooltipBorderColor;
            chart.update();
        }
    });
}

// Initialize Theme
document.addEventListener('DOMContentLoaded', () => {
    initTheme();
    
    // Add event listener to theme toggle button if it exists
    const themeToggle = document.getElementById('themeToggle');
    if (themeToggle) {
        themeToggle.addEventListener('click', toggleTheme);
    }
    
    // Update charts after a short delay to ensure they are created
    setTimeout(() => {
        const currentTheme = document.documentElement.getAttribute('data-theme') || 'light';
        updateChartTheme(currentTheme);
    }, 1000);
});

// Initial load
fetchPredictions();
setInterval(fetchPredictions, 5000);
