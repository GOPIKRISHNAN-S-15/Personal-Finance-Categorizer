import sys
import os
sys.path.append(os.getcwd())
from app.model_training import SPARK_AVAILABLE
print(f"SPARK_AVAILABLE: {SPARK_AVAILABLE}")
