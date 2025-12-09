"""
Test script to verify Spark connection and basic functionality
"""
import os
import sys
import logging

# Add the project root to the path
sys.path.insert(0, os.path.dirname(__file__))

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_spark_connection():
    """Test if we can connect to Spark and run basic operations."""
    print("=" * 60)
    print("Testing Spark Connection")
    print("=" * 60)
    
    try:
        # Try to import PySpark
        print("\n1. Importing PySpark...")
        from pyspark.sql import SparkSession
        print("   ✓ PySpark imported successfully!")
        
        # Create Spark session
        print("\n2. Creating Spark session...")
        spark = SparkSession.builder \
            .appName("ConnectionTest") \
            .master("local[*]") \
            .config("spark.ui.port", "4045") \
            .config("spark.ui.enabled", "true") \
            .config("spark.driver.host", "localhost") \
            .config("spark.driver.bindAddress", "127.0.0.1") \
            .getOrCreate()
        
        print("   ✓ Spark session created!")
        print(f"   Spark Version: {spark.version}")
        
        # Test basic operations
        print("\n3. Testing basic Spark operations...")
        
        # Create a simple DataFrame
        data = [("Alice", 25), ("Bob", 30), ("Charlie", 35)]
        columns = ["Name", "Age"]
        df = spark.createDataFrame(data, columns)
        
        # Show the DataFrame
        print("   Created DataFrame:")
        df.show()
        
        # Perform a simple aggregation
        avg_age = df.agg({"Age": "avg"}).collect()[0][0]
        print(f"   Average age: {avg_age}")
        
        # Count rows
        row_count = df.count()
        print(f"   Row count: {row_count}")
        
        print("\n4. Spark UI Information:")
        print("   Spark UI should be available at: http://localhost:4045")
        print("   (If not, try ports 4046, 4047, etc.)")
        
        # Clean up
        spark.stop()
        print("\n   ✓ Spark session stopped successfully!")
        
        print("\n" + "=" * 60)
        print("Spark Connection Test: PASSED")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"\n   ✗ Error: {str(e)}")
        print("\n" + "=" * 60)
        print("Spark Connection Test: FAILED")
        print("=" * 60)
        return False

if __name__ == "__main__":
    test_spark_connection()