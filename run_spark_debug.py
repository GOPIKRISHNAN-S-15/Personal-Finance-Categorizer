#!/usr/bin/env python3
"""
Run the Personal Finance Categorizer in debug mode to keep Spark UI alive
"""

import os
import sys
import logging
import time
from pyspark_finance_analyzer import main as run_analyzer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

if __name__ == "__main__":
    try:
        logger.info("=" * 80)
        logger.info("STARTING PERSONAL FINANCE CATEGORIZER IN DEBUG MODE")
        logger.info("=" * 80)
        logger.info("Spark UI will remain active at http://localhost:4040")
        logger.info("Press Ctrl+C to stop the application")
        logger.info("=" * 80 + "\n")
        
        # Run the analyzer in debug mode
        run_analyzer(debug_mode=True)
        
    except KeyboardInterrupt:
        logger.info("\nApplication stopped by user")
    except Exception as e:
        logger.error(f"Error in debug execution: {e}", exc_info=True)
        sys.exit(1)
    finally:
        logger.info("\n" + "=" * 80)
        logger.info("THANK YOU FOR USING PERSONAL FINANCE CATEGORIZER")
        logger.info("=" * 80)
