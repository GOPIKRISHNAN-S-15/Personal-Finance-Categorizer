import os
import sys
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Fix JAVA_HOME to use short path to avoid space issues
os.environ['JAVA_HOME'] = 'C:\\Progra~1\\Java\\jdk-17'
os.environ['PYSPARK_PYTHON'] = sys.executable
os.environ['PYSPARK_DRIVER_PYTHON'] = sys.executable

os.environ['SPARK_LAUNCHER_DEBUG'] = '1'

def test_spark_init():
    try:
        logger.info("Testing Spark Session Initialization...")
        logger.info(f"Using JAVA_HOME: {os.environ.get('JAVA_HOME')}")
        
        from pyspark.sql import SparkSession
        
        # Create directories
        os.makedirs("/tmp/spark-events", exist_ok=True)
        os.makedirs("spark-warehouse", exist_ok=True)
        
        spark = SparkSession.builder \
            .appName("TestSpark") \
            .master("local[*]") \
            .config("spark.ui.port", "4040") \
            .config("spark.ui.enabled", "true") \
            .config("spark.driver.bindAddress", "127.0.0.1") \
            .config("spark.driver.host", "localhost") \
            .config("spark.sql.adaptive.enabled", "true") \
            .config("spark.sql.adaptive.coalescePartitions.enabled", "true") \
            .config("spark.sql.shuffle.partitions", "4") \
            .config("spark.default.parallelism", "4") \
            .config("spark.driver.memory", "2g") \
            .getOrCreate()
            
        logger.info("Spark Session created successfully!")
        logger.info(f"Spark Version: {spark.version}")
        spark.stop()
        return True
    except Exception as e:
        logger.error(f"Spark Init Failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_spark_init()
