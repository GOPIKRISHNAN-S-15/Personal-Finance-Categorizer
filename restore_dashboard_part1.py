"""
Restore dashboard.html with complete code and line chart for Category-wise Monthly Spending
"""

# Complete dashboard.html content with line chart (not stacked area)
dashboard_html = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Finance Analytics Dashboard</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <link href="{{ url_for('static', filename='style.css') }}" rel="stylesheet">
    <style>
      .sidebar {
        height: 100vh;
        position: fixed;
        top: 0;
        left: 0;
        width: 250px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px 0;
        box-shadow: 3px 0 10px rgba(0,0,0,0.1);
        z-index: 1000;
        overflow-y: auto;
      }
      
      .sidebar .nav-link {
        color: white !important;
        padding: 12px 20px;
        margin: 5px 10px;
        border-radius: 8px;
        transition: all 0.3s ease;
      }
      
      .sidebar .nav-link:hover {
        background: rgba(255,255,255,0.1);
        transform: translateX(5px);
      }
      
      .sidebar .nav-link.active {
        background: rgba(255,255,255,0.2);
        font-weight: 600;
      }
      
      .main-content {
        margin-left: 250px;
        padding: 20px;
        width: calc(100% - 250px);
      }
      
      .dashboard-card {
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        transition: transform 0.3s ease;
        height: 100%;
      }
      
      .dashboard-card:hover {
        transform: translateY(-5px);
      }
      
      .chart-container {
        position: relative;
        height: 300px;
        width: 100%;
      }
      
      .chart-title {
        font-size: 1.1rem;
        font-weight: 600;
        margin-bottom: 15px;
        color: #333;
      }
      
      .hero-section {
        background: linear-gradient(135deg, #6a11cb 0%, #2575fc 100%);
        color: white;
        padding: 2rem 0;
        margin-bottom: 2rem;
        border-radius: 0 0 10px 10px;
      }
      
      .stat-card {
        text-align: center;
        padding: 1.5rem;
        border-radius: 10px;
        background: white;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
      }
      
      .stat-number {
        font-size: 1.2rem;
        font-weight: 700;
        color: #2575fc;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }
      
      #totalSpent {
        font-size: 1rem;
      }
      
      @media (min-width: 768px) {
        .stat-number {
          font-size: 1.4rem;
        }
        
        #totalSpent {
          font-size: 1.1rem;
        }
      }
      
      @media (min-width: 992px) {
        .stat-number {
          font-size: 1.6rem;
        }
        
        #totalSpent {
          font-size: 1.3rem;
        }
      }
      
      .stat-label {
        font-size: 0.9rem;
        color: #6c757d;
      }
      
      .footer {
        background: #f8f9fa;
        padding: 1.5rem 0;
        margin-top: 2rem;
      }
      
      @media (max-width: 768px) {
        .chart-container {
          height: 250px;
        }
        .main-content {
          margin-left: 0;
          width: 100%;
          padding: 10px;
        }
        .sidebar {
          width: 100%;
          height: auto;
          position: relative;
        }
      }
    </style>
</head>
<body>
    <!-- Sidebar Navigation -->
    <div class="sidebar">
      <div class="text-center mb-4">
        <h4 class="text-white"><i class="fas fa-chart-pie me-2"></i>FinanceCategorizer</h4>
      </div>
      <ul class="nav flex-column">
        <li class="nav-item">
          <a class="nav-link home-link" href="/"><i class="fas fa-home me-2"></i> Home</a>
        </li>
        <li class="nav-item">
          <a class="nav-link features-link" href="/features"><i class="fas fa-star me-2"></i> Features</a>
        </li>
        <li class="nav-item">
          <a class="nav-link analysis-link" href="/analysis"><i class="fas fa-chart-line me-2"></i> Analysis</a>
        </li>
        <li class="nav-item">
          <a class="nav-link dashboard-link active" href="/dashboard"><i class="fas fa-tachometer-alt me-2"></i> Dashboard</a>
        </li>
                <li class="nav-item">
                    <a class="nav-link spark-link" href="/spark"><i class="fas fa-bolt me-2"></i> Spark UI</a>
                </li>
        <li class="nav-item">
          <a class="nav-link vision-link" href="/vision"><i class="fas fa-eye me-2"></i> Vision</a>
        </li>
        <li class="nav-item">
          <a class="nav-link about-link" href="/about"><i class="fas fa-user me-2"></i> About Us</a>
        </li>
        <li class="nav-item">
          <a class="nav-link contact-link" href="/contact"><i class="fas fa-envelope me-2"></i> Contact</a>
        </li>
        <li class="nav-item">
          <a class="nav-link login-link" href="/logout"><i class="fas fa-sign-out-alt me-2"></i> Logout</a>
        </li>
      </ul>
    </div>
    
    <div class="main-content">

    <!-- Hero Section -->
    <div class="hero-section">
        <div class="container-fluid">
            <div class="d-flex justify-content-between align-items-center">
                <div>
                    <h1><i class="fas fa-tachometer-alt me-2"></i>Finance Analytics Dashboard</h1>
                    <p class="lead">Comprehensive insights into your financial patterns and spending behavior</p>
                </div>
                <div>
                    <button class="btn btn-light" onclick="refreshDashboard()">
                        <i class="fas fa-sync-alt me-1"></i>Refresh Data
                    </button>
                </div>
            </div>
        </div>
    </div>

    <!-- Main Content -->
    <main>
        <!-- Stats Cards -->
        <div class="row g-3 g-md-4 mb-4">
            <div class="col-6 col-md-3">
                <div class="stat-card h-100">
                    <div class="stat-number" id="totalTransactions">0</div>
                    <div class="stat-label">Total Transactions</div>
                </div>
            </div>
            <div class="col-6 col-md-3">
                <div class="stat-card h-100">
                    <div class="stat-number" id="totalSpent">₹0</div>
                    <div class="stat-label">Total Spent</div>
                </div>
            </div>
            <div class="col-6 col-md-3">
                <div class="stat-card h-100">
                    <div class="stat-number" id="categoriesCount">0</div>
                    <div class="stat-label">Categories</div>
                </div>
            </div>
            <div class="col-6 col-md-3">
                <div class="stat-card h-100">
                    <div class="stat-number" id="paymentMethods">0</div>
                    <div class="stat-label">Payment Methods</div>
                </div>
            </div>
        </div>

        <!-- Charts Row 1 -->
        <div class="row g-4 mb-4">
            <div class="col-lg-6">
                <div class="card dashboard-card">
                    <div class="card-body">
                        <h5 class="chart-title"><i class="fas fa-chart-line me-2"></i>Monthly Spending Trend</h5>
                        <div class="chart-container">
                            <canvas id="monthlySpendingChart"></canvas>
                        </div>
                    </div>
                </div>
            </div>
            <div class="col-lg-6">
                <div class="card dashboard-card">
                    <div class="card-body">
                        <h5 class="chart-title"><i class="fas fa-chart-bar me-2"></i>Spending by Category</h5>
                        <div class="chart-container">
                            <canvas id="categorySpendingChart"></canvas>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Charts Row 2 -->
        <div class="row g-4 mb-4">
            <div class="col-lg-6">
                <div class="card dashboard-card">
                    <div class="card-body">
                        <h5 class="chart-title"><i class="fas fa-credit-card me-2"></i>Payment Method Distribution</h5>
                        <div class="chart-container">
                            <canvas id="paymentMethodChart"></canvas>
                        </div>
                    </div>
                </div>
            </div>
            <div class="col-lg-6">
                <div class="card dashboard-card">
                    <div class="card-body">
                        <h5 class="chart-title"><i class="fas fa-store me-2"></i>Merchant Type Distribution</h5>
                        <div class="chart-container">
                            <canvas id="merchantTypeChart"></canvas>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Charts Row 3 -->
        <div class="row g-4 mb-4">
            <div class="col-lg-6">
                <div class="card dashboard-card">
                    <div class="card-body">
                        <h5 class="chart-title"><i class="fas fa-calendar-day me-2"></i>Daily Spending Pattern</h5>
                        <div class="chart-container">
                            <canvas id="dailySpendingChart"></canvas>
                        </div>
                    </div>
                </div>
            </div>
            <div class="col-lg-6">
                <div class="card dashboard-card">
                    <div class="card-body">
                        <h5 class="chart-title"><i class="fas fa-layer-group me-2"></i>Category-wise Monthly Spending</h5>
                        <div class="chart-container">
                            <canvas id="categoryMonthlyChart"></canvas>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </main>

    <!-- Footer -->
    <footer class="footer">
        <div class="container-fluid">
            <div class="text-center text-muted">
                <small>Created with <i class="fas fa-heart text-danger"></i> using Python and Machine Learning</small>
            </div>
        </div>
    </footer>
    </div>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <script>
'''

# Write first part
with open('templates/dashboard_part1.html', 'w', encoding='utf-8') as f:
    f.write(dashboard_html)

print("Part 1 written successfully")
print(f"Length: {len(dashboard_html)} characters")
