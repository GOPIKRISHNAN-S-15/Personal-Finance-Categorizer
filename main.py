import os
import sys

# ==================== WINDOWS SPARK COMPATIBILITY ====================
# CRITICAL: Set these BEFORE any other imports to avoid PySpark caching wrong paths
os.environ['JAVA_HOME'] = 'C:\\Progra~1\\Java\\jdk-17'
os.environ['PYSPARK_PYTHON'] = sys.executable
os.environ['PYSPARK_DRIVER_PYTHON'] = sys.executable
os.environ['SPARK_LOCAL_IP'] = '127.0.0.1'
os.environ['PYTHONIOENCODING'] = 'utf-8'
os.environ['SPARK_LAUNCHER_DEBUG'] = '0'

# Create necessary directories for Spark
os.makedirs("spark-warehouse", exist_ok=True)

# Now import everything else
import logging
import atexit
import subprocess
import io
import time
import threading
import requests
from urllib.request import urlopen
from urllib.error import URLError

from app.routes import create_app
from app.database import init_db

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('app.log')
    ]
)
logger = logging.getLogger(__name__)

logger.info("✅ Spark environment configured")


# ==================== SPARK UI MANAGEMENT ====================
def find_available_port(start_port=4040, max_attempts=10):
    """Find an available port for Spark UI."""
    import socket
    for port in range(start_port, start_port + max_attempts):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(('localhost', port))
                return port
        except OSError:
            continue
    return start_port  # Fallback to original port

def wait_for_spark_ui(port=4040, timeout=30):
    """Wait for Spark UI to become available."""
    logger.info(f"🕐 Waiting for Spark UI on port {port}...")
    start_time = time.time()
    
    while time.time() - start_time < timeout:
        try:
            response = urlopen(f'http://localhost:{port}', timeout=5)
            if response.getcode() == 200:
                logger.info(f"✅ Spark UI is now LIVE at: http://localhost:{port}")
                return True
        except URLError:
            pass
        except Exception as e:
            pass
        
        time.sleep(2)
    
    logger.warning(f"⚠️  Spark UI did not become available on port {port} within {timeout} seconds")
    return False

def trigger_spark_ui_initialization(trainer):
    """Force Spark UI to start by creating actual Spark jobs."""
    try:
        logger.info("🚀 Starting Spark UI initialization...")
        
        if not trainer.spark_available or trainer.spark is None:
            logger.warning("Spark not available for UI initialization")
            return False

        # Create multiple Spark operations to ensure UI starts
        spark = trainer.spark
        
        # Operation 1: Create RDD and count
        logger.info("Creating test RDD...")
        rdd = spark.sparkContext.parallelize(range(1, 1001))
        count1 = rdd.count()
        logger.info(f"RDD count: {count1}")
        
        # Operation 2: Create DataFrame and process
        logger.info("Creating test DataFrame...")
        data = [("Transaction_A", 100.0, "Category_X"), 
                ("Transaction_B", 200.0, "Category_Y"),
                ("Transaction_C", 300.0, "Category_Z")] * 100  # Multiply to create more data
        
        columns = ["Description", "Amount", "Category"]
        df = spark.createDataFrame(data, columns)
        
        # Multiple DataFrame operations
        row_count = df.count()
        distinct_categories = df.select("Category").distinct().count()
        total_amount = df.agg({"Amount": "sum"}).collect()[0][0]
        
        logger.info(f"DataFrame operations completed:")
        logger.info(f"  - Rows: {row_count}")
        logger.info(f"  - Categories: {distinct_categories}")
        logger.info(f"  - Total Amount: {total_amount}")
        
        # Operation 3: Show some data
        df.show(5)
        
        # Operation 4: Group by and aggregate
        category_totals = df.groupBy("Category").agg({"Amount": "sum"}).collect()
        
        logger.info("✅ All Spark operations completed - UI should be active")
        return True
        
    except Exception as e:
        logger.error(f"❌ Error during Spark UI initialization: {str(e)}")
        return False

def check_spark_ui_ports():
    """Check which ports Spark UI might be running on."""
    common_ports = [4040, 4041, 4042, 4043, 4044]
    active_ports = []
    
    for port in common_ports:
        try:
            response = urlopen(f'http://localhost:{port}', timeout=2)
            if response.getcode() == 200:
                active_ports.append(port)
        except:
            pass
    
    return active_ports

# ==================== GLOBAL SPARK SESSION ====================
global_spark_session = None

def shutdown_spark():
    """Gracefully shutdown Spark session on app exit."""
    global global_spark_session
    if global_spark_session is not None:
        try:
            logger.info("Shutting down Spark session...")
            global_spark_session.stop()
            logger.info("✅ Spark closed successfully")
        except Exception as e:
            logger.warning(f"⚠️  Error closing Spark: {str(e)}")

# Register shutdown hook
atexit.register(shutdown_spark)

def main():
    """Start the Personal Finance Categorizer application."""
    try:
        logger.info("=" * 80)
        logger.info("STARTING PERSONAL FINANCE CATEGORIZER")
        logger.info("=" * 80)
        
        with open("app_startup_status.txt", "w") as f:
            f.write("Startup begun\n")

        
        # ===== STEP 1: Create Flask application =====
        logger.info("Creating Flask application...")
        app = create_app()
        
        # ===== STEP 2: Initialize database =====
        logger.info("Initializing database...")
        init_db()
        
        # ===== STEP 3: Skip Spark on Windows =====
        # Spark has known issues on Windows with signal handlers conflicting with web server
        # Dashboard will work with database only, Spark can be enabled in future for preprocessing
        spark_initialized = False
        logger.warning("⏭️  Skipping Spark initialization on Windows (known signal handler conflicts)")
        logger.info("💡 Dashboard will use database directly; ML predictions will use scikit-learn")
        
        # ===== STEP 4: Configure Flask =====
        app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret')
        
        # ===== STEP 5: Load/train the ML model =====
        # Skip synchronous model training during startup to avoid scipy circular imports
        # Model will be trained on first use or via CSV upload
        logger.info("⏭️  Skipping model training at startup (will train on first use)")
        
        # Store a flag for background training
        app.config['STARTUP_COMPLETE'] = True
        
        # ===== STEP 6: Final startup status =====
        port = int(os.environ.get('PORT', 5000))
        logger.info(f"✅ Starting Flask server on http://localhost:{port}")
        logger.info("📊 Running in database-only mode (Spark disabled on Windows)")
        
        logger.info("=" * 80)
        logger.info("SERVER STARTUP COMPLETE")
        logger.info("=" * 80)
        
        # Start Flask server
        app.run(host='0.0.0.0', port=port, debug=False, use_reloader=False, threaded=True)
        
    except Exception as e:
        logger.error(f"❌ Error starting application: {e}", exc_info=True)
        raise

if __name__ == '__main__':
    main()