import os
import sys
import logging

# Global flag for PySpark availability
SPARK_AVAILABLE = False

# Try to import PySpark, but handle if it's not available
try:
    from pyspark.sql import SparkSession
    from pyspark.sql.functions import col
    SPARK_AVAILABLE = True
except ImportError as e:
    SparkSession = None
    logging.warning(f"PySpark not available: {e}")

import pandas as pd
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_DIR = os.path.join(os.getcwd(), 'models')
os.makedirs(MODEL_DIR, exist_ok=True)
MODEL_PATH = os.path.join(MODEL_DIR, 'finance_spark_model')
LABEL_PATH = os.path.join(MODEL_DIR, 'label_mappings.json')

# Global Spark session reference for UI monitoring
_spark_session = None

class Trainer:
    def __init__(self):
        """Initialize the trainer with PySpark for preprocessing and scikit-learn for ML."""
        self.spark = None
        self.spark_available = SPARK_AVAILABLE  # Store local copy
        self.model = None
        self.pipeline = None
        self.label_mappings = {}
        
        logger.info("Trainer initialized")

    def load_model(self):
        """Load the trained model - simplified to always retrain for Windows compatibility."""
        # Always return None to force retraining (avoid Windows filesystem issues)
        return None

    def train_from_dataframe(self, df):
        """
        Train Random Forest model using scikit-learn with Spark preprocessing.
        
        Args:
            df: Pandas DataFrame with columns ['Description', 'Amount', 'Label'] or ['Description', 'Amount', 'Category']
        """
        try:
            # Handle both 'Label' and 'Category' columns
            label_col = 'Label' if 'Label' in df.columns else 'Category'
            
            # Remove rows with missing critical values
            df = df.dropna(subset=['Description', label_col])
            df = df[df['Description'].str.strip() != '']  # Remove empty descriptions
            
            logger.info(f"🔍 Training on {len(df)} samples")
            logger.info(f"🎯 Using label column: {label_col}")
            logger.info(f"📊 Categories found: {df[label_col].nunique()} unique categories")
            logger.info(f"📊 Category distribution: {df[label_col].value_counts().head(10).to_dict()}")
            
            # ==================== SPARK PREPROCESSING ====================
            # Use Spark for data preprocessing if available
            if self.spark_available and self.spark is not None:
                logger.info("Preprocessing data with Spark...")
                
                try:
                    # Convert pandas DataFrame to Spark DataFrame
                    spark_df = self.spark.createDataFrame(df)
                    
                    # Log initial row count
                    logger.info(f"Spark DataFrame created with schema: {spark_df.schema}")
                    
                    # Perform Spark transformations
                    # 1. Drop rows with null values in critical columns
                    spark_df = spark_df.na.drop(subset=['Description', 'Amount', label_col])
                    
                    # 2. Select relevant columns only
                    spark_df = spark_df.select('Description', 'Amount', label_col)
                    
                    # ===== SPARK ACTION: Persist to Memory and register temp view =====
                    # This makes the DataFrame visible in the "Storage" tab of the Spark UI
                    from pyspark import StorageLevel
                    # Persist the DataFrame
                    spark_df.persist(StorageLevel.MEMORY_AND_DISK)
                    logger.info("Spark DataFrame persisted to MEMORY_AND_DISK")

                    # Register a unique temporary view and cache the table so it appears in the Storage tab
                    try:
                        import time
                        view_name = f"cached_transactions_{int(time.time())}"
                        spark_df.createOrReplaceTempView(view_name)
                        # cacheTable ensures the table is cached in the catalog
                        self.spark.catalog.cacheTable(view_name)
                        logger.info(f"Registered and cached temp view: {view_name}")
                    except Exception as view_err:
                        logger.warning(f"Could not register/cache temp view: {view_err}")

                    # ===== SPARK ACTION: Execute count() for UI visibility =====
                    # This triggers a Spark job and materializes persisted blocks for the Storage tab
                    row_count = spark_df.count()
                    logger.info(f"Spark action executed: count() = {row_count} records")
                    logger.info("Spark UI: http://localhost:4040 should now show entries under Storage")

                    # 3. Convert back to pandas for sklearn pipeline
                    # Keep the Spark cache alive (do not unpersist immediately) so the Storage tab shows the cached DataFrame
                    df = spark_df.toPandas()
                    logger.info(f"Converted back to pandas DataFrame ({len(df)} rows)")
                    
                except Exception as spark_error:
                    logger.warning(f"Spark preprocessing encountered an error: {str(spark_error)}")
                    logger.warning("Continuing with original pandas DataFrame")
                    # Continue with original DataFrame if Spark preprocessing fails
            else:
                logger.warning("Spark not available or not initialized, using pandas directly")
            
            # ==================== SCIKIT-LEARN TRAINING ====================
            # The rest of the training uses the original scikit-learn pipeline
            # This section is UNCHANGED from the original implementation
            
            # Check if we have enough data
            if len(df) < 5:
                logger.warning("⚠️  Insufficient data for training (need at least 5 samples)")
                return None
            
            # Ensure Amount column exists
            if 'Amount' not in df.columns:
                logger.warning("Amount column not found, creating dummy amounts")
                df['Amount'] = 100.0
            
            # Convert Amount to numeric
            df['Amount'] = pd.to_numeric(df['Amount'], errors='coerce').fillna(100.0)
            
            logger.info("Training Random Forest model with scikit-learn...")
            
            # Import sklearn components
            from sklearn.feature_extraction.text import TfidfVectorizer
            from sklearn.ensemble import RandomForestClassifier
            from sklearn.pipeline import Pipeline
            from sklearn.compose import ColumnTransformer
            from sklearn.preprocessing import StandardScaler
            from sklearn.model_selection import train_test_split
            from sklearn.metrics import accuracy_score
            import re
            
            # Preprocess text data (unchanged)
            def preprocess_text(text):
                if pd.isna(text):
                    return ""
                text = str(text).lower()
                text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
                text = re.sub(r'\s+', ' ', text).strip()
                return text
            
            # Apply text preprocessing
            df['Description'] = df['Description'].apply(preprocess_text)
            
            # Prepare features
            X = df[['Amount', 'Description']]
            y = df[label_col]
            
            # Create TF-IDF vectorizer for text (improved parameters)
            tfidf = TfidfVectorizer(
                max_features=1500,  # Reduced from 2000 to focus on important terms
                stop_words='english',
                min_df=1,  # Include rare terms (important for categorization)
                max_df=0.95,  # Exclude very common terms
                ngram_range=(1, 2),  # Include unigrams and bigrams for better context
                sublinear_tf=True  # Use sublinear term frequency scaling
            )
            
            # Create column transformer (unchanged)
            preprocessor = ColumnTransformer(
                transformers=[
                    ('text', tfidf, 'Description'),
                    ('amount', StandardScaler(), [0])
                ],
                remainder='drop'
            )
            
            # Create sklearn pipeline (unchanged)
            self.pipeline = Pipeline([
                ('preprocessor', preprocessor),
                ('classifier', RandomForestClassifier(
                    n_estimators=200,  # Increased from 100 for better accuracy
                    max_depth=20,  # Increased from 15 to allow deeper trees
                    random_state=42,
                    min_samples_leaf=2,  # Reduced from 5 to be more sensitive
                    min_samples_split=4,  # Added for better split decisions
                    max_features='sqrt',  # Use sqrt for feature selection
                    n_jobs=-1,  # Use all processors
                    class_weight='balanced'  # Handle imbalanced categories
                ))
            ])
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
            
            # Check if we have enough data for both training and testing
            if len(X_train) < 5 or len(X_test) < 2:
                logger.warning("Insufficient data for train/test split, using all data for training")
                X_train = X
                y_train = y
                X_test = X
                y_test = y
            
            # Train model with sklearn (unchanged)
            logger.info("Fitting scikit-learn RandomForest model...")
            self.model = self.pipeline.fit(X_train, y_train)
            
            # Evaluate model (unchanged)
            y_pred = self.pipeline.predict(X_test)
            accuracy = accuracy_score(y_test, y_pred)
            logger.info(f"✅ Model Accuracy: {accuracy:.4f}")
            
            # Store label mappings
            unique_labels = sorted(y.unique())
            self.label_mappings = {str(i): label for i, label in enumerate(unique_labels)}
            
            logger.info(f'✅ Categories trained: {list(self.label_mappings.values())}')
            logger.info(f'✅ Total categories: {len(self.label_mappings)}')
            
            return self.model
            
        except Exception as e:
            logger.error(f"Error in training: {str(e)}", exc_info=True)
            raise

    def ensure_trained(self):
        """Ensure a trained model is available, train with real data if necessary."""
        # Try multiple CSV paths to find the real dataset
        csv_paths = [
            os.path.join(os.getcwd(), 'Preprocessed_personal_finance_transactions.csv'),
            os.path.join(os.getcwd(), 'personal_finance_transactions_5000_INR.csv'),
        ]
        
        for csv_path in csv_paths:
            if os.path.exists(csv_path):
                logger.info(f'🔍 Found dataset: {csv_path}')
                logger.info(f'Training with real data ({csv_path})...')
                try:
                    df = pd.read_csv(csv_path)
                    logger.info(f'✅ Loaded {len(df)} transactions from dataset')
                    
                    # Rename 'Category' to 'Label' if needed
                    if 'Category' in df.columns and 'Label' not in df.columns:
                        df['Label'] = df['Category']
                    
                    # Ensure we have the required columns
                    if 'Description' not in df.columns or 'Label' not in df.columns:
                        logger.error(f'Dataset missing required columns. Available: {df.columns.tolist()}')
                        continue
                    
                    # Filter to only Description and Label columns
                    df = df[['Description', 'Label']].copy()
                    
                    # Add Amount column with random values if missing (for model compatibility)
                    if 'Amount' not in df.columns:
                        df['Amount'] = pd.Series([100.0] * len(df), index=df.index)
                    
                    logger.info(f'📊 Unique categories: {df["Label"].unique().tolist()}')
                    logger.info(f'📊 Category distribution: {df["Label"].value_counts().to_dict()}')
                    
                    model = self.train_from_dataframe(df)
                    if model:
                        logger.info('✅ Model training complete with real dataset')
                        return model
                except Exception as e:
                    logger.error(f'❌ Error loading {csv_path}: {str(e)}')
                    logger.error(f'Traceback: {e}', exc_info=True)
                    # Continue to next path
        
        # Fallback: create small synthetic dataset to seed model
        logger.warning('⚠️  Real data not found, training with synthetic data...')
        data = pd.DataFrame([
            {'Description': 'Starbucks coffee', 'Amount': 4.5, 'Label': 'Food'},
            {'Description': 'McDonalds burger', 'Amount': 8.5, 'Label': 'Food'},
            {'Description': 'KFC chicken', 'Amount': 12.0, 'Label': 'Food'},
            {'Description': 'Walmart shopping', 'Amount': 78.2, 'Label': 'Grocery'},
            {'Description': 'Tesco groceries', 'Amount': 95.0, 'Label': 'Grocery'},
            {'Description': 'Target purchase', 'Amount': 120.5, 'Label': 'Grocery'},
            {'Description': 'Uber ride', 'Amount': 12.3, 'Label': 'Transport'},
            {'Description': 'Lyft taxi', 'Amount': 18.0, 'Label': 'Transport'},
            {'Description': 'Metro ticket', 'Amount': 5.0, 'Label': 'Transport'},
            {'Description': 'Nike shoes', 'Amount': 89.99, 'Label': 'Clothing'},
            {'Description': 'Adidas jacket', 'Amount': 120.0, 'Label': 'Clothing'},
            {'Description': 'Zara shirt', 'Amount': 45.0, 'Label': 'Clothing'},
            {'Description': 'Apple iPhone', 'Amount': 999.0, 'Label': 'Electronics'},
            {'Description': 'Samsung TV', 'Amount': 650.0, 'Label': 'Electronics'},
            {'Description': 'Dell laptop', 'Amount': 850.0, 'Label': 'Electronics'},
            {'Description': 'Netflix subscription', 'Amount': 15.99, 'Label': 'Entertainment'},
            {'Description': 'Spotify premium', 'Amount': 9.99, 'Label': 'Entertainment'},
            {'Description': 'Disney+ monthly', 'Amount': 12.99, 'Label': 'Entertainment'}
        ])

        model = self.train_from_dataframe(data)
        logger.info('Model training complete with synthetic data')
        return model

    def predict_batch(self, records):
        """
        Make predictions using trained scikit-learn model.
        
        Args:
            records: List of dicts with 'Description' and 'Amount' keys
            
        Returns:
            List of prediction results with probabilities
        """
        try:
            if self.model is None:
                logger.warning("No model available, training...")
                self.ensure_trained()

            # ==================== SPARK DEBUG JOB ====================
            # Force real Spark job execution for UI visibility
            if self.spark_available and self.spark:
                try:
                    sdf = self.spark.createDataFrame(records)
                    sdf = sdf.repartition(12)  # force many tasks
                    from pyspark.sql.functions import col
                    sdf = sdf.withColumn("debug_col", col("Amount") * 1.0)
                    count_val = sdf.count()    # triggers Spark job
                    logger.info(f"[Spark Debug Job] Processed rows: {count_val}")
                except Exception as e:
                    logger.warning(f"Spark debug job failed: {e}")
            # =========================================================
            
            # Use scikit-learn for prediction (unchanged)
            logger.info("Predicting with scikit-learn RandomForest...")
            
            import re
            
            # Convert records to DataFrame
            df = pd.DataFrame(records)
            
            # Preprocess text data (unchanged)
            def preprocess_text(text):
                if pd.isna(text):
                    return ""
                text = str(text).lower()
                text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
                text = re.sub(r'\s+', ' ', text).strip()
                return text
            
            # Apply text preprocessing
            df['Description'] = df['Description'].apply(preprocess_text)
            
            # Make predictions with sklearn (unchanged)
            predictions = self.model.predict(df[['Amount', 'Description']])
            
            # Get prediction probabilities
            try:
                probabilities = self.model.predict_proba(df[['Amount', 'Description']])
                # Get class labels
                if hasattr(self.model.named_steps['classifier'], 'classes_'):
                    classes = self.model.named_steps['classifier'].classes_
                else:
                    classes = list(self.label_mappings.values())
            except:
                # If predict_proba is not available, use dummy probabilities
                probabilities = [[1.0] for _ in predictions]
                classes = predictions
            
            # Format results (unchanged)
            results = []
            for i, (record, pred) in enumerate(zip(records, predictions)):
                # Get confidence (probability of predicted class)
                confidence = 0.0
                top_categories = []
                
                if i < len(probabilities):
                    prob_row = probabilities[i]
                    # Get top 3 predictions
                    top_indices = sorted(range(len(prob_row)), 
                                       key=lambda j: prob_row[j], 
                                       reverse=True)[:3]
                    
                    top_categories = [
                        {
                            'category': str(classes[idx]) if idx < len(classes) else f"Category_{idx}",
                            'probability': float(prob_row[idx])
                        }
                        for idx in top_indices
                    ]
                    
                    # Confidence is the probability of the predicted class
                    if len(prob_row) > 0:
                        confidence = float(max(prob_row))
                
                results.append({
                    'description': record.get('Description', ''),
                    'amount': float(record.get('Amount', 0)),
                    'predicted_category': str(pred),
                    'confidence': confidence,
                    'top_categories': top_categories
                })
            
            logger.info(f"Predicted {len(results)} records using sklearn")
            return results
            
        except Exception as e:
            logger.error(f"Error in prediction: {str(e)}", exc_info=True)
            return [{
                'description': rec.get('Description', ''),
                'amount': float(rec.get('Amount', 0)),
                'predicted_category': 'Unknown',
                'confidence': 0.0,
                'top_categories': [{'category': 'Unknown', 'probability': 1.0}]
            } for rec in records]

    def get_spark_info(self):
        """Get current Spark job and task information."""
        if not self.spark or not self.spark_available:
            return {
                'available': False,
                'message': 'PySpark is not available'
            }
        
        try:
            sc = self.spark.sparkContext
            status = sc.statusTracker()
            
            # Get executor information
            executor_status = sc.getExecutorMemoryStatus()
            executors = []
            for executor_id, (used_mem, max_mem) in executor_status.items():
                executors.append({
                    'executor_id': str(executor_id),
                    'used_memory_mb': used_mem / (1024 * 1024),
                    'max_memory_mb': max_mem / (1024 * 1024)
                })
            
            # Get running tasks info
            stage_infos = []
            try:
                # Get list of running stages
                running_stages = status.getExecutorInfos()
                stage_infos.append({
                    'stage_name': 'Task Information',
                    'executors_count': len(executors),
                    'task_status': 'Active' if executors else 'Idle'
                })
            except:
                pass
            
            spark_info = {
                'available': True,
                'ui_url': 'http://localhost:4040',
                'app_name': 'FinanceCategorizer',
                'executors': executors,
                'stage_info': stage_infos,
                'memory_info': {
                    'total_executors': len(executors),
                    'default_parallelism': sc.defaultParallelism
                }
            }
            
            return spark_info
        except Exception as e:
            logger.warning(f"Error getting Spark info: {str(e)}")
            return {
                'available': True,
                'ui_url': 'http://localhost:4040',
                'app_name': 'FinanceCategorizer',
                'message': f'Spark UI available at http://localhost:4040 (Error retrieving live metrics: {str(e)})'
            }

    def initialize_spark(self):
        """Initialize Spark session in local mode with detailed logging."""
        logger.info("Attempting to initialize Spark session...")
        
        # Check if already initialized
        if self.spark is not None:
            logger.info("Spark session already initialized")
            return True

        if self.spark_available:
            # Initialize Spark session with configuration optimized for Windows
            # Purpose: Use Spark for data preprocessing only, activate Spark Web UI
            try:
                logger.info("PySpark is available, attempting to create SparkSession...")
                
                from pyspark.sql import SparkSession
                
                # Create directories
                os.makedirs("spark-warehouse", exist_ok=True)

                
                self.spark = SparkSession.builder \
                    .appName("FinanceCategorizer") \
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
                    .config("spark.driver.memory", "2g") \
                    .getOrCreate()
                
                # ==================== SPARK WARM-UP BLOCK ====================
                # Purpose: Populate Spark UI tabs (Jobs, Stages, Storage, etc.) immediately
                try:
                    logger.info("Running Spark warm-up job to populate UI...")
                    # 1. Create a small DataFrame and store in self to prevent GC
                    self.warmup_df = self.spark.range(10000).repartition(4)
                    
                    # 2. Persist it to ensure it shows up in Storage tab
                    from pyspark import StorageLevel
                    self.warmup_df.persist(StorageLevel.MEMORY_AND_DISK)
                    
                    # 3. Trigger action to materialize cache and populate Jobs/Stages/Tasks
                    count = self.warmup_df.count()
                    
                    # 4. Register as temp view for SQL tab visibility
                    self.warmup_df.createOrReplaceTempView("warmup_data")
                    self.spark.catalog.cacheTable("warmup_data")
                    
                    logger.info(f"Warm-up cache created and visible under Storage tab in Spark UI (Count: {count})")
                except Exception as w_err:
                    logger.warning(f"Spark warm-up failed: {w_err}")
                # =============================================================
                
                # Reduce logging
                self.spark.sparkContext.setLogLevel("WARN")
                
                # Store global reference for monitoring
                global _spark_session
                _spark_session = self.spark
                
                # Set spark_available to True after successful initialization
                self.spark_available = True
                
                logger.info("Spark session initialized successfully")
                logger.info(f"Spark version: {self.spark.version}")
                logger.info(f"Spark UI available at: http://localhost:4040")
                logger.info("Spark will be used for preprocessing; scikit-learn for ML model")
                
                return True
                
            except Exception as e:
                logger.error(f"Failed to initialize Spark session: {str(e)}", exc_info=True)
                logger.warning("Falling back to sklearn implementation")
                # Update the module-level flag
                import sys
                import importlib
                current_module = sys.modules[__name__]
                current_module.SPARK_AVAILABLE = False
                self.spark_available = False
                self.spark = None
                return False
        else:
            logger.warning("PySpark not installed, using sklearn fallback")
            self.spark_available = False
            self.spark = None
            return False
    
    def __del__(self):
        """Clean up Spark session."""
        # DO NOT stop Spark session - keep it alive for UI
        pass
