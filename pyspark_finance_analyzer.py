#!/usr/bin/env python3
"""
Personal Finance Categorizer - PySpark Edition
Complete data processing using Apache Spark
All operations run inside PySpark with UI monitoring at localhost:4040

Debug Mode:
  Set DEBUG_SPARK_UI=True to enable Spark UI with longer job durations
  Access UI at: http://localhost:4040
"""

import os
import sys
import logging
import time
import argparse
from datetime import datetime

# PySpark imports
from pyspark.sql import SparkSession, Window
from pyspark import StorageLevel
from pyspark.sql.functions import (
    col, when, otherwise, count, sum as spark_sum, avg, max as spark_max, 
    min as spark_min, round as spark_round, desc, asc, lit,
    concat_ws, trim, lower, regexp_replace, upper, to_date,
    year, month, dayofweek, hour
)
from pyspark.sql.types import StructType, StructField, StringType, DoubleType, IntegerType

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============================================================================
# 1. SPARK SESSION INITIALIZATION
# ============================================================================

def create_spark_session(debug_mode=False):
    """
    Initialize Spark Session with optimized configuration
    
    Args:
        debug_mode (bool): If True, enables additional logging and UI features
    """
    logger.info("=" * 80)
    logger.info("INITIALIZING SPARK SESSION FOR FINANCE CATEGORIZATION")
    if debug_mode:
        logger.info("DEBUG MODE ENABLED - Spark UI will remain active")
    logger.info("=" * 80)
    
    builder = SparkSession.builder \
        .master("local[*]") \
        .appName("FinanceCategorizer" + ("-DEBUG" if debug_mode else "")) \
        .config("spark.sql.shuffle.partitions", "16" if debug_mode else "4") \
        .config("spark.default.parallelism", "16" if debug_mode else "4") \
        .config("spark.ui.enabled", "true") \
        .config("spark.ui.port", "4040") \
        .config("spark.driver.host", "localhost") \
        .config("spark.driver.bindAddress", "127.0.0.1") \
        .config("spark.sql.adaptive.enabled", "true") \
        .config("spark.sql.adaptive.coalescePartitions.enabled", "true")
    
    if debug_mode:
        builder = builder \
            .config("spark.eventLog.enabled", "true") \
            .config("spark.eventLog.dir", "/tmp/spark-events") \
            .config("spark.history.fs.logDirectory", "/tmp/spark-events") \
            .config("spark.driver.memory", "2g") \
            .config("spark.executor.memory", "2g")
    
    spark = builder.getOrCreate()
    
    # ==================== SPARK WARM-UP BLOCK ====================
    # Purpose: Populate Spark UI tabs (Jobs, Stages, Storage, etc.) immediately
    try:
        logger.info("Running Spark warm-up job to populate UI...")
        # 1. Create a small DataFrame
        # Attach to spark object to prevent Garbage Collection from unpersisting it
        spark.warmup_df = spark.range(10000).repartition(4)
        
        # 2. Persist it to ensure it shows up in Storage tab
        from pyspark import StorageLevel
        spark.warmup_df.persist(StorageLevel.MEMORY_AND_DISK)
        
        # 3. Trigger action to materialize cache and populate Jobs/Stages/Tasks
        count = spark.warmup_df.count()
        
        # 4. Register as temp view for SQL tab visibility
        spark.warmup_df.createOrReplaceTempView("warmup_data")
        spark.catalog.cacheTable("warmup_data")
        
        logger.info(f"Warm-up cache created and visible under Storage tab in Spark UI (Count: {count})")
    except Exception as w_err:
        logger.warning(f"Spark warm-up failed: {w_err}")
    # =============================================================
    
    # Set appropriate log level
    spark.sparkContext.setLogLevel("INFO" if debug_mode else "WARN")
    
    logger.info(f"✓ Spark Version: {spark.version}")
    logger.info(f"✓ Application Name: {spark.sparkContext.appName}")
    logger.info(f"✓ UI available at: http://localhost:4040")
    logger.info(f"✓ Master: {spark.sparkContext.master}")
    logger.info(f"✓ Debug Mode: {'Enabled' if debug_mode else 'Disabled'}")
    
    return spark


# ============================================================================
# 2. DATA LOADING
# ============================================================================

def load_csv_to_spark(spark, filepath):
    """
    Load CSV file into Spark DataFrame
    Includes schema inference and validation
    
    ACTION: This triggers Spark to read the file
    """
    logger.info("\n" + "=" * 80)
    logger.info("LOADING DATA FROM CSV")
    logger.info("=" * 80)
    
    if not os.path.exists(filepath):
        logger.error(f"File not found: {filepath}")
        raise FileNotFoundError(f"Dataset not found at: {filepath}")
    
    try:
        # Load CSV with header and automatic schema inference
        df = spark.read.csv(
            filepath,
            header=True,
            inferSchema=True,
            mode="PERMISSIVE"
        )
        
        logger.info(f"✓ CSV loaded successfully: {filepath}")
        
        # ACTION: Persist DataFrame to ensure it shows up in Storage Tab
        # We use createOrReplaceTempView and cacheTable as it's more reliable for the UI
        df.createOrReplaceTempView("transactions_data")
        spark.catalog.cacheTable("transactions_data")
        logger.info("✓ DataFrame registered as 'transactions_data' and cached")
        
        # ACTION: Count rows to trigger Spark action
        row_count = df.count()
        logger.info(f"✓ Total records loaded: {row_count:,}")
        
        # Display schema
        logger.info("\nData Schema:")
        df.printSchema()
        
        # Show sample data
        logger.info("\nSample Data (first 5 rows):")
        df.show(5, truncate=True)
        
        return df
        
    except Exception as e:
        logger.error(f"Error loading CSV: {e}")
        raise


# ============================================================================
# 3. DATA VALIDATION & CLEANING
# ============================================================================

def validate_and_clean_data(df):
    """
    Validate and clean the data
    - Check for null values
    - Validate amount values
    - Ensure category consistency
    
    ACTION: count(), show() trigger Spark actions
    """
    logger.info("\n" + "=" * 80)
    logger.info("DATA VALIDATION & CLEANING")
    logger.info("=" * 80)
    
    # Check original data quality
    logger.info(f"Original record count: {df.count():,}")
    
    # Show null value counts
    logger.info("\nNull value analysis:")
    null_counts = df.select(
        [count(when(col(c).isNull(), c)).alias(c) for c in df.columns]
    )
    null_counts.show()
    
    # Remove rows with null values in critical columns
    df_clean = df.na.drop(subset=["Description", "Amount", "Category", "Date"])
    
    # Filter for valid amounts (positive values)
    df_clean = df_clean.filter(col("Amount") > 0)
    
    logger.info(f"✓ Records after cleaning: {df_clean.count():,}")
    
    # Show data types
    logger.info("\nColumn data types:")
    for name, dtype in df_clean.dtypes:
        logger.info(f"  {name}: {dtype}")
    
    return df_clean


# ============================================================================
# 4. DATA TRANSFORMATION & FEATURE ENGINEERING
# ============================================================================

def transform_and_engineer_features(df):
    """
    Transform data and engineer new features
    - Standardize category names
    - Extract date components
    - Create spending brackets
    - Categorize payment methods
    
    ACTION: show() triggers Spark action
    """
    logger.info("\n" + "=" * 80)
    logger.info("DATA TRANSFORMATION & FEATURE ENGINEERING")
    logger.info("=" * 80)
    
    # Parse date column
    df = df.withColumn("TransactionDate", to_date(col("Date"), "yyyy-MM-dd"))
    
    # Extract date components
    df = df.withColumn("Year", year(col("TransactionDate")))
    df = df.withColumn("Month", month(col("TransactionDate")))
    df = df.withColumn("DayOfWeek", dayofweek(col("TransactionDate")))
    
    # Standardize category names
    df = df.withColumn(
        "StandardizedCategory",
        when(lower(col("Category")).isin(
            ["food", "restaurant", "dining", "groceries", "grocery"]),
            "Food & Grocery"
        ).when(lower(col("Category")).isin(
            ["transport", "uber", "taxi", "bus", "travel"]),
            "Transport & Travel"
        ).when(lower(col("Category")).isin(
            ["entertainment", "movies", "streaming", "sports"]),
            "Entertainment"
        ).when(lower(col("Category")).isin(
            ["shopping", "clothing", "fashion", "apparel"]),
            "Clothing & Shopping"
        ).when(lower(col("Category")).isin(
            ["electronics", "gadgets", "computer", "mobile"]),
            "Electronics"
        ).when(lower(col("Category")).isin(
            ["utilities", "bills", "phone", "internet", "electricity"]),
            "Utilities & Bills"
        ).otherwise(
            trim(col("Category"))
        )
    )
    
    # Create spending bracket (transaction size classification)
    df = df.withColumn(
        "SpendingBracket",
        when(col("Amount") < 500, "Low")
        .when(col("Amount") < 2000, "Medium")
        .when(col("Amount") < 5000, "High")
        .otherwise("Very High")
    )
    
    # Categorize time of day
    df = df.withColumn(
        "TimeCategory",
        when(upper(col("TimeOfDay")) == "MORNING", "Morning (6-12)")
        .when(upper(col("TimeOfDay")) == "AFTERNOON", "Afternoon (12-18)")
        .when(upper(col("TimeOfDay")) == "EVENING", "Evening (18-21)")
        .otherwise("Night (21-6)")
    )
    
    # Standardize payment method
    df = df.withColumn(
        "PaymentType",
        when(lower(col("PaymentMethod")).isin(
            ["debit card", "credit card", "card"]),
            "Card"
        ).when(lower(col("PaymentMethod")).isin(
            ["upi", "gpay", "paytm"]),
            "Digital Wallet"
        ).when(lower(col("PaymentMethod")).isin(
            ["net banking", "bank transfer"]),
            "Bank Transfer"
        ).when(lower(col("PaymentMethod")) == "cash",
            "Cash"
        ).otherwise(
            trim(col("PaymentMethod"))
        )
    )
    
    logger.info("✓ Feature engineering completed")
    logger.info("\nTransformed data sample:")
    df.select(
        "Description", "Amount", "Category", 
        "StandardizedCategory", "SpendingBracket"
    ).show(5, truncate=True)
    
    return df


# ============================================================================
# 5. CATEGORY-BASED ANALYSIS
# ============================================================================

def analyze_spending_by_category(df):
    """
    Analyze spending patterns by category
    
    ACTION: groupBy().agg() followed by show() triggers Spark actions
    """
    logger.info("\n" + "=" * 80)
    logger.info("SPENDING ANALYSIS BY CATEGORY")
    logger.info("=" * 80)
    
    # Group by standardized category and calculate metrics
    category_analysis = df.groupBy("StandardizedCategory").agg(
        count(col("Amount")).alias("TransactionCount"),
        spark_sum("Amount").alias("TotalSpent"),
        spark_round(avg("Amount"), 2).alias("AvgTransaction"),
        spark_max("Amount").alias("MaxTransaction"),
        spark_min("Amount").alias("MinTransaction")
    ).orderBy(desc("TotalSpent"))
    
    logger.info("Total Spending by Category:")
    category_analysis.show(truncate=False)
    
    # ACTION: Collect to get results
    category_data = category_analysis.collect()
    logger.info(f"✓ {len(category_data)} categories found")
    
    return category_analysis


# ============================================================================
# 6. PAYMENT METHOD ANALYSIS
# ============================================================================

def analyze_payment_methods(df):
    """
    Analyze payment method distribution
    
    ACTION: groupBy().agg() with show() triggers Spark actions
    """
    logger.info("\n" + "=" * 80)
    logger.info("PAYMENT METHOD ANALYSIS")
    logger.info("=" * 80)
    
    payment_analysis = df.groupBy("PaymentType").agg(
        count(col("Amount")).alias("Frequency"),
        spark_sum("Amount").alias("TotalAmount"),
        spark_round(avg("Amount"), 2).alias("AvgAmount"),
        spark_round(
            (count(col("Amount")) * 100) / df.count(), 2
        ).alias("PercentageUsed")
    ).orderBy(desc("Frequency"))
    
    logger.info("Payment Method Usage:")
    payment_analysis.show(truncate=False)
    
    return payment_analysis


# ============================================================================
# 7. TIME-BASED ANALYSIS
# ============================================================================

def analyze_temporal_patterns(df):
    """
    Analyze spending patterns over time
    
    ACTION: groupBy().agg() with show() triggers Spark actions
    """
    logger.info("\n" + "=" * 80)
    logger.info("TEMPORAL SPENDING PATTERNS")
    logger.info("=" * 80)
    
    # Monthly spending
    monthly_spending = df.groupBy("Month", "StandardizedCategory").agg(
        spark_sum("Amount").alias("MonthlyAmount"),
        count(col("Amount")).alias("Transactions")
    ).orderBy("Month", desc("MonthlyAmount"))
    
    logger.info("Monthly Spending by Category:")
    monthly_spending.show(10, truncate=False)
    
    # Time of day analysis
    time_analysis = df.groupBy("TimeCategory").agg(
        count(col("Amount")).alias("TransactionCount"),
        spark_sum("Amount").alias("TotalAmount"),
        spark_round(avg("Amount"), 2).alias("AvgAmount")
    ).orderBy(desc("TotalAmount"))
    
    logger.info("\nSpending by Time of Day:")
    time_analysis.show(truncate=False)
    
    return monthly_spending, time_analysis


# ============================================================================
# 8. HIGH-VALUE TRANSACTION ANALYSIS
# ============================================================================

def identify_high_value_transactions(df):
    """
    Identify high-value transactions using window functions
    
    ACTION: show(), take() trigger Spark actions
    """
    logger.info("\n" + "=" * 80)
    logger.info("HIGH-VALUE TRANSACTION ANALYSIS")
    logger.info("=" * 80)
    
    # Define window for ranking
    window_spec = Window.partitionBy("StandardizedCategory").orderBy(desc("Amount"))
    
    # Add rank within each category
    df_ranked = df.withColumn(
        "RankInCategory",
        rank().over(window_spec)
    ).filter(col("RankInCategory") <= 3)
    
    high_value = df_ranked.select(
        "Description", "Amount", "StandardizedCategory", 
        "RankInCategory", "PaymentType"
    ).orderBy("StandardizedCategory", "RankInCategory")
    
    logger.info("Top 3 Transactions per Category:")
    high_value.show(truncate=False)
    
    return high_value


# ============================================================================
# 9. SPENDING BRACKET ANALYSIS
# ============================================================================

def analyze_spending_brackets(df):
    """
    Analyze transaction size distribution
    
    ACTION: groupBy().agg() with show() triggers Spark actions
    """
    logger.info("\n" + "=" * 80)
    logger.info("SPENDING BRACKET DISTRIBUTION")
    logger.info("=" * 80)
    
    bracket_analysis = df.groupBy("SpendingBracket").agg(
        count(col("Amount")).alias("Count"),
        spark_sum("Amount").alias("Total"),
        spark_round(avg("Amount"), 2).alias("Average"),
        spark_round(
            (count(col("Amount")) * 100) / df.count(), 2
        ).alias("Percentage")
    ).orderBy(
        when(col("SpendingBracket") == "Low", 1)
        .when(col("SpendingBracket") == "Medium", 2)
        .when(col("SpendingBracket") == "High", 3)
        .otherwise(4)
    )
    
    logger.info("Transaction Size Distribution:")
    bracket_analysis.show(truncate=False)
    
    return bracket_analysis


# ============================================================================
# 10. LOCATION-BASED ANALYSIS
# ============================================================================

def analyze_location_spending(df):
    """
    Analyze spending patterns by location
    
    ACTION: groupBy().agg() with show() triggers Spark actions
    """
    logger.info("\n" + "=" * 80)
    logger.info("LOCATION-BASED SPENDING ANALYSIS")
    logger.info("=" * 80)
    
    location_analysis = df.groupBy("Location").agg(
        count(col("Amount")).alias("Transactions"),
        spark_sum("Amount").alias("TotalSpent"),
        spark_round(avg("Amount"), 2).alias("AvgTransaction")
    ).orderBy(desc("TotalSpent"))
    
    logger.info("Top Cities by Total Spending:")
    location_analysis.show(10, truncate=False)
    
    return location_analysis


# ============================================================================
# 11. MERCHANT TYPE ANALYSIS
# ============================================================================

def analyze_merchant_types(df):
    """
    Analyze spending by merchant type
    
    ACTION: groupBy().agg() with show() triggers Spark actions
    """
    logger.info("\n" + "=" * 80)
    logger.info("MERCHANT TYPE ANALYSIS")
    logger.info("=" * 80)
    
    merchant_analysis = df.groupBy("MerchantType").agg(
        count(col("Amount")).alias("Frequency"),
        spark_sum("Amount").alias("TotalAmount"),
        spark_round(avg("Amount"), 2).alias("AvgAmount")
    ).orderBy(desc("TotalAmount"))
    
    logger.info("Spending by Merchant Type:")
    merchant_analysis.show(truncate=False)
    
    return merchant_analysis


# ============================================================================
# 12. ACCOUNT TYPE ANALYSIS
# ============================================================================

def analyze_account_usage(df):
    """
    Analyze spending patterns by account type
    
    ACTION: groupBy().agg() with show() triggers Spark actions
    """
    logger.info("\n" + "=" * 80)
    logger.info("ACCOUNT TYPE ANALYSIS")
    logger.info("=" * 80)
    
    account_analysis = df.groupBy("AccountType").agg(
        count(col("Amount")).alias("TransactionCount"),
        spark_sum("Amount").alias("TotalSpent"),
        spark_round(avg("Amount"), 2).alias("AvgSpent")
    ).orderBy(desc("TotalSpent"))
    
    logger.info("Spending by Account Type:")
    account_analysis.show(truncate=False)
    
    return account_analysis


# ============================================================================
# 13. TRANSACTION TYPE ANALYSIS
# ============================================================================

def analyze_transaction_types(df):
    """
    Analyze debit vs credit transactions
    
    ACTION: groupBy().agg() with show() triggers Spark actions
    """
    logger.info("\n" + "=" * 80)
    logger.info("TRANSACTION TYPE ANALYSIS")
    logger.info("=" * 80)
    
    transaction_analysis = df.groupBy("TransactionType").agg(
        count(col("Amount")).alias("Count"),
        spark_sum("Amount").alias("Total"),
        spark_round(avg("Amount"), 2).alias("Average")
    )
    
    logger.info("Debit vs Credit Distribution:")
    transaction_analysis.show(truncate=False)
    
    return transaction_analysis


# ============================================================================
# 14. COMPREHENSIVE SUMMARY REPORT
# ============================================================================

def generate_summary_report(df):
    """
    Generate comprehensive financial summary
    
    ACTION: Multiple actions triggered (count, show, collect)
    """
    logger.info("\n" + "=" * 80)
    logger.info("COMPREHENSIVE FINANCIAL SUMMARY REPORT")
    logger.info("=" * 80)
    
    # Overall statistics
    total_records = df.count()
    
    summary_stats = df.agg(
        spark_sum("Amount").alias("TotalSpent"),
        spark_round(avg("Amount"), 2).alias("AvgTransaction"),
        spark_max("Amount").alias("MaxTransaction"),
        spark_min("Amount").alias("MinTransaction"),
        count("Amount").alias("TransactionCount")
    )
    
    logger.info("\nOverall Statistics:")
    summary_stats.show(truncate=False)
    
    # Collect summary for display
    summary = summary_stats.collect()[0]
    
    logger.info("\n" + "-" * 80)
    logger.info(f"Total Records Processed: {total_records:,}")
    logger.info(f"Total Amount Spent: ₹{summary['TotalSpent']:,.2f}")
    logger.info(f"Average Per Transaction: ₹{summary['AvgTransaction']:,.2f}")
    logger.info(f"Maximum Transaction: ₹{summary['MaxTransaction']:,.2f}")
    logger.info(f"Minimum Transaction: ₹{summary['MinTransaction']:,.2f}")
    logger.info(f"Total Transactions: {summary['TransactionCount']:,}")
    logger.info("-" * 80)
    
    return summary


# ============================================================================
# 15. EXPORT RESULTS
# ============================================================================

def export_analysis_results(df, output_path, results_dict):
    """
    Export analysis results to CSV files
    
    ACTION: df.write.csv() triggers Spark action
    """
    logger.info("\n" + "=" * 80)
    logger.info("EXPORTING ANALYSIS RESULTS")
    logger.info("=" * 80)
    
    try:
        # Create output directory if it doesn't exist
        os.makedirs(output_path, exist_ok=True)
        
        # Export main analysis dataframe
        for name, result_df in results_dict.items():
            output_file = os.path.join(output_path, f"{name}")
            
            # Write to CSV
            result_df.coalesce(1).write.mode("overwrite").option(
                "header", "true"
            ).csv(output_file)
            
            logger.info(f"✓ Exported: {name}")
        
        logger.info(f"✓ All results exported to: {output_path}")
        
    except Exception as e:
        logger.error(f"Error exporting results: {e}")


# ============================================================================
# 16. CONVERT TO PANDAS FOR DISPLAY (Optional)
# ============================================================================

def display_final_results_as_pandas(df, limit=20):
    """
    Convert final results to Pandas for easier display
    Only done at the end for visualization purposes
    
    ACTION: df.toPandas() internally uses collect()
    """
    logger.info("\n" + "=" * 80)
    logger.info("FINAL RESULTS (Converted to Pandas for Display)")
    logger.info("=" * 80)
    
    try:
        # Convert to Pandas (internal collect action)
        pandas_df = df.limit(limit).toPandas()
        
        logger.info(f"\nFirst {limit} records in Pandas format:")
        logger.info(f"\n{pandas_df.to_string()}")
        
        return pandas_df
        
    except Exception as e:
        logger.error(f"Error converting to Pandas: {e}")
        return None


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def slow_down_operations(df, spark):
    """Add artificial delays and repartitioning to slow down operations"""
    logger.info("Debug mode: Adding artificial delays to extend job duration...")
    
    # Repartition to create more tasks
    df = df.repartition(16)
    
    # Add a small delay to each partition
    from pyspark.sql.functions import rand, lit
    
    # Force computation with multiple operations
    df = df.withColumn("__debug_delay", (rand() * 0.1).cast("float"))
    df = df.cache()
    
    # Force computation with count
    count = df.count()
    logger.info(f"Processed {count} records with debug delays")
    
    return df

def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(description='Personal Finance Categorizer with PySpark')
    parser.add_argument('--debug', action='store_true', 
                       help='Enable debug mode (keeps Spark UI alive and adds delays)')
    parser.add_argument('--input', type=str, default='data/transactions.csv',
                       help='Path to input CSV file')
    return parser.parse_args()

def main(debug_mode=False, input_file=None):
    """
    Main function orchestrating all PySpark operations
    
    Args:
        debug_mode (bool): If True, enables debug features
        input_file (str): Path to input CSV file
    """
    logger.info("=" * 80)
    logger.info("PERSONAL FINANCE CATEGORIZER - PYSPARK EDITION")
    if debug_mode:
        logger.info("DEBUG MODE: Spark UI will remain active at http://localhost:4040")
    logger.info("=" * 80)
    
    try:
        # Initialize Spark Session with debug settings
        spark = create_spark_session(debug_mode=debug_mode)
        
        # Load and process data
        filepath = input_file or "data/transactions.csv"
        df = load_csv_to_spark(spark, filepath)
        
        if debug_mode:
            df = slow_down_operations(df, spark)
        
        # Clean and validate
        df = validate_and_clean_data(df)
        
        # Transform and engineer features
        df = transform_and_engineer_features(df)
        
        # Perform analyses
        category_results = analyze_spending_by_category(df)
        payment_results = analyze_payment_methods(df)
        monthly_results, time_results = analyze_temporal_patterns(df)
        high_value_results = identify_high_value_transactions(df)
        bracket_results = analyze_spending_brackets(df)
        location_results = analyze_location_spending(df)
        merchant_results = analyze_merchant_types(df)
        account_results = analyze_account_usage(df)
        transaction_results = analyze_transaction_types(df)
        
        # Generate summary
        summary = generate_summary_report(df)
        
        # Export results
        results_export = {
            "category_analysis": category_results,
            "payment_analysis": payment_results,
            "location_analysis": location_results,
            "merchant_analysis": merchant_results,
            "bracket_analysis": bracket_results
        }
        export_analysis_results(df, "./analysis_output", results_export)
        
        # Optional: Display sample in Pandas
        display_final_results_as_pandas(df.select(
            "Description", "Amount", "StandardizedCategory", 
            "SpendingBracket", "PaymentType", "Location"
        ), limit=20)
        
        # Final message
        logger.info("\n" + "=" * 80)
        logger.info("✓ PYSPARK FINANCE ANALYSIS COMPLETED SUCCESSFULLY")
        logger.info("=" * 80)
        logger.info("\n📊 Spark UI is available at: http://localhost:4040")
        logger.info("🔍 Check the Spark UI to see:")
        logger.info("   - Jobs that were executed")
        logger.info("   - Stages and tasks breakdown")
        logger.info("   - Task execution timeline")
        logger.info("   - Executor memory usage")
        logger.info("\n💾 Analysis results exported to: ./analysis_output/")
        logger.info("=" * 80 + "\n")
        
    except Exception as e:
        logger.error(f"Fatal error in main execution: {e}", exc_info=True)
        sys.exit(1)
        
    finally:
        # Stop Spark Session
        if spark:
            logger.info("\nStopping Spark Session...")
            spark.stop()
            logger.info("✓ Spark Session stopped")


if __name__ == "__main__":
    # Parse command line arguments
    args = parse_arguments()
    
    try:
        # Run main with debug mode
        main(debug_mode=args.debug, input_file=args.input)
    except Exception as e:
        logger.error(f"Error in main execution: {str(e)}", exc_info=True)
        raise
    except Exception as e:
        logger.error(f"Error in main execution: {str(e)}", exc_info=True)
        raise
    finally:
        # Keep the Spark UI alive if in debug mode
        if 'args' in locals() and args.debug:
            try:
                logger.info("\n" + "="*80)
                logger.info("SPARK UI IS RUNNING AT: http://localhost:4040")
                logger.info("Press Ctrl+C to stop the Spark session...")
                logger.info("="*80 + "\n")
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                logger.info("\nShutting down Spark session...")
                if 'spark' in locals():
                    spark.stop()
                    logger.info("Spark session stopped.")
