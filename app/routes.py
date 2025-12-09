import os
import logging
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from app.database import validate_user, add_user, add_transaction, add_prediction, get_top_predictions, save_prediction, save_transaction, get_recent_predictions, get_recent_transactions, get_monthly_spending, get_spending_by_category, get_payment_method_distribution, get_merchant_type_distribution, get_daily_spending_pattern, get_category_wise_monthly_spending, get_conn
from app.model_training import Trainer
import threading
import pandas as pd
from datetime import datetime
import json
from functools import wraps
import csv
import io
import time

logger = logging.getLogger(__name__)

def create_app():
    app = Flask(__name__, template_folder='../templates', static_folder='../static')
    app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret')

    # Create trainer and keep as app attribute
    app.trainer = Trainer()

    def login_required(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user' not in session:
                return redirect(url_for('login'))
            return f(*args, **kwargs)
        return decorated_function

    @app.route('/')
    def home():
        return render_template('home.html')

    @app.route('/features')
    def features():
        return render_template('features.html')

    @app.route('/contact', methods=['GET', 'POST'])
    def contact():
        if request.method == 'POST':
            name = request.form.get('name')
            email = request.form.get('email')
            message = request.form.get('message')
            logger.info('Contact form submitted: %s <%s> %s', name, email, message)
            return render_template('contact.html', success=True)
        return render_template('contact.html')

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if request.method == 'POST':
            username = request.form.get('username')
            password = request.form.get('password')
            if validate_user(username, password):
                session['user'] = username
                return redirect(url_for('analysis'))
            # try to create user for simplicity
            add_user(username, password)
            session['user'] = username
            return redirect(url_for('analysis'))
        return render_template('login.html')

    @app.route('/logout')
    def logout():
        session.pop('user', None)
        return redirect(url_for('home'))

    @app.route('/vision')
    @login_required
    def vision():
        return render_template('vision.html')

    @app.route('/about')
    @login_required
    def about():
        return render_template('about.html')

    @app.route('/analysis')
    @login_required
    def analysis():
        return render_template('analysis.html')
    
    @app.route('/dashboard')
    @login_required
    def dashboard():
        return render_template('dashboard.html')
    
    @app.route('/spark')
    @login_required
    def spark():
        return render_template('spark.html')

    # Spark Monitoring API endpoints
    @app.route('/api/spark_info')
    def api_spark_info():
        try:
            spark_info = app.trainer.get_spark_info()
            return jsonify({
                'success': True,
                'data': spark_info
            })
        except Exception as e:
            logger.error(f'Error getting Spark info: {str(e)}')
            return jsonify({
                'success': False,
                'error': str(e)
            }), 500

    @app.route('/api/spark_status')
    def api_spark_status():
        """Get real-time Spark status and UI link."""
        try:
            # If Spark is not initialized, try to initialize it
            if app.trainer.spark is None:
                app.trainer.initialize_spark()
            
            # Check BOTH conditions: spark is not None AND spark_available is True
            if app.trainer.spark is not None and app.trainer.spark_available:
                return jsonify({
                    'status': 'running',
                    'ui_url': 'http://localhost:4040'
                })
            else:
                return jsonify({
                    'status': 'unavailable',
                    'message': 'Spark not running'
                })
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': str(e)
            })

    @app.route('/api/spark_jobs')
    def api_spark_jobs():
        """Get information about Spark jobs."""
        try:
            if app.trainer.spark is None or not app.trainer.spark_available:
                return jsonify({
                    'available': False,
                    'message': 'PySpark is not initialized'
                })
            
            sc = app.trainer.spark.sparkContext
            status_tracker = sc.statusTracker()
            
            jobs_info = {
                'available': True,
                'ui_url': 'http://localhost:4040',
                'message': 'Visit the Spark UI at port 4040 to see job and task allocation',
                'executor_count': len(sc.getExecutorMemoryStatus()),
                'default_parallelism': sc.defaultParallelism,
                'app_id': sc.applicationId if hasattr(sc, 'applicationId') else 'N/A'
            }
            
            return jsonify(jobs_info)
        except Exception as e:
            logger.error(f'Error getting Spark jobs: {str(e)}')
            return jsonify({
                'available': False,
                'error': str(e)
            })

    @app.route('/api/test_spark')
    def api_test_spark():
        """Test Spark functionality with a simple job."""
        try:
            # Check if Spark is available
            if app.trainer.spark is None or not app.trainer.spark_available:
                return jsonify({'spark_job': 'error', 'message': 'Spark not available'})
            
            # Run a tiny Spark job
            df = app.trainer.spark.createDataFrame([(1,'A'),(2,'B')], ['id','name'])
            count = df.count()
            
            return jsonify({'spark_job': 'success', 'count': count})
        except Exception as e:
            logger.error(f'Spark test failed: {str(e)}', exc_info=True)
            return jsonify({'spark_job': 'error', 'message': str(e)})


    # API endpoints
    @app.route('/api/predict', methods=['POST'])
    def predict():
        try:
            data = request.get_json()
            if not data:
                return jsonify({'error': 'No data provided'}), 400
            
            description = data.get('description', '').strip()
            amount = float(data.get('amount', 0))
        
            if not description:
                return jsonify({'error': 'Description is required'}), 400
        
            # Get prediction (single prediction for efficiency)
            start_time = time.time()
            result = app.trainer.predict_batch([{'Description': description, 'Amount': amount}])
            prediction_time = time.time() - start_time
        
            if not result or not result[0]:
                app.logger.error('Empty prediction result')
                return jsonify({'error': 'Failed to make prediction'}), 500
            
            prediction = result[0]
        
            # Save to database in a non-blocking way
            try:
                # Save transaction
                transaction_id = add_transaction(description, amount)
                if transaction_id:
                    # Save prediction
                    add_prediction(
                        transaction_id=transaction_id,
                        predicted_label=prediction['predicted_category'],
                        probability=float(prediction['confidence']),
                        top_categories=prediction.get('top_categories', [])
                    )
            except Exception as db_error:
                app.logger.error(f'Database error: {str(db_error)}')
                # Don't fail the request if database save fails
        
            response = {
                'prediction': prediction['predicted_category'],
                'confidence': float(prediction['confidence']),
                'top_categories': prediction.get('top_categories', []),
                'processing_time': f"{prediction_time:.3f}s"
            }
        
            app.logger.info(f"Prediction successful: {response}")
            return jsonify(response)
        
        except ValueError as ve:
            app.logger.error(f'Validation error: {str(ve)}')
            return jsonify({'error': 'Invalid input data'}), 400
        except Exception as e:
            app.logger.error(f'Unexpected error: {str(e)}', exc_info=True)
            return jsonify({'error': 'Internal server error'}), 500

    @app.route('/api/predictions')
    def api_predictions():
        try:
            predictions = get_recent_predictions(10)
            return jsonify({
                'success': True,
                'predictions': predictions
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    @app.route('/api/transactions')
    def api_transactions():
        try:
            transactions = get_recent_transactions(10)
            return jsonify({
                'success': True,
                'transactions': transactions
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    # CSV Upload endpoint
    @app.route('/api/upload_csv', methods=['POST'])
    def upload_csv():
        try:
            if 'file' not in request.files:
                return jsonify({'error': 'No file provided'}), 400
            
            file = request.files['file']
            if file.filename == '':
                return jsonify({'error': 'No file selected'}), 400
            
            if not file.filename.endswith('.csv'):
                return jsonify({'error': 'Invalid file type. Please upload a CSV file'}), 400
            
            # Read the CSV file
            file.stream.seek(0)  # Reset file pointer to beginning
            content = file.stream.read().decode('utf-8')

            # Save uploaded file as the canonical preprocessed dataset so Trainer can use it
            try:
                dst_path = os.path.join(os.getcwd(), 'Preprocessed_personal_finance_transactions.csv')
                with open(dst_path, 'w', encoding='utf-8') as out_f:
                    out_f.write(content)
                app.logger.info(f"Saved uploaded CSV to {dst_path}")
            except Exception as e:
                app.logger.error(f"Failed to save uploaded CSV: {e}")

            stream = io.StringIO(content)
            csv_reader = csv.DictReader(stream)
            
            # Normalize column names to lowercase for robust handling
            fieldnames = [f.lower() for f in csv_reader.fieldnames] if csv_reader.fieldnames else []
            
            # Collect all rows for batch processing
            rows_to_insert = []
            rows_to_categorize = []  # Rows that need categorization
            
            for row in csv_reader:
                try:
                    # Create a case-insensitive lookup dictionary
                    row_lower = {k.lower(): v for k, v in row.items()}
                    
                    # Extract data from CSV row using lowercase keys
                    date = row_lower.get('date', None)
                    description = row_lower.get('description', '')
                    amount = float(row_lower.get('amount', 0))
                    category = row_lower.get('category', None)
                    payment_method = row_lower.get('paymentmethod', row_lower.get('payment_method', None))
                    merchant_type = row_lower.get('merchanttype', row_lower.get('merchant_type', None))
                    month = row_lower.get('month', None)
                    
                    # If category is missing or empty, we need to categorize it
                    if not category or category.strip() == '':
                        rows_to_categorize.append({
                            'date': date,
                            'description': description,
                            'amount': amount,
                            'payment_method': payment_method,
                            'merchant_type': merchant_type,
                            'month': month
                        })
                    else:
                        rows_to_insert.append((date, description, amount, category, payment_method, merchant_type, month))
                        
                except Exception as e:
                    app.logger.error(f'Error processing row: {str(e)}')
                    continue
            
            # If there are rows that need categorization, use the ML model
            if rows_to_categorize:
                try:
                    # Prepare data for prediction
                    prediction_data = [
                        {'Description': row['description'], 'Amount': row['amount']}
                        for row in rows_to_categorize
                    ]
                    
                    # Get predictions
                    predictions = app.trainer.predict_batch(prediction_data)
                    
                    # Add categorized rows to insert list
                    for i, (row, prediction) in enumerate(zip(rows_to_categorize, predictions)):
                        predicted_category = prediction.get('predicted_category', 'Unknown')
                        rows_to_insert.append((
                            row['date'],
                            row['description'],
                            row['amount'],
                            predicted_category,
                            row['payment_method'],
                            row['merchant_type'],
                            row['month']
                        ))
                except Exception as pred_error:
                    app.logger.error(f'Error during categorization: {str(pred_error)}')
                    # Continue with rows that already had categories
            
            # Batch insert all rows (clear existing data first)
            if rows_to_insert:
                conn = get_conn()
                cursor = conn.cursor()
                
                # Clear existing data
                cursor.execute('DELETE FROM transactions')
                cursor.execute('DELETE FROM predictions')
                
                # Insert new data
                cursor.executemany('''
                    INSERT INTO transactions (date, description, amount, category, payment_method, merchant_type, month)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', rows_to_insert)
                conn.commit()
                conn.close()
                processed_count = len(rows_to_insert)
            else:
                processed_count = 0

            # Trigger background retrain using the uploaded dataset (non-blocking)
            def _retrain_from_uploaded():
                try:
                    # Ensure Spark session is initialized on the trainer (if available)
                    try:
                        if hasattr(app, 'trainer') and hasattr(app.trainer, 'initialize_spark'):
                            app.trainer.initialize_spark()
                    except Exception as e:
                        app.logger.debug(f"Trainer Spark init skipped: {e}")

                    # Load the saved canonical CSV and retrain
                    try:
                        df_all = pd.read_csv(os.path.join(os.getcwd(), 'Preprocessed_personal_finance_transactions.csv'))
                        app.logger.info(f"Retraining model on uploaded dataset ({len(df_all)} rows) in background")
                        app.trainer.train_from_dataframe(df_all)
                        app.logger.info("Background retrain complete")
                    except Exception as e:
                        app.logger.error(f"Background retrain failed: {e}")
                except Exception:
                    app.logger.exception('Unexpected error in background retrain')

            try:
                t = threading.Thread(target=_retrain_from_uploaded, daemon=True)
                t.start()
            except Exception as e:
                app.logger.error(f"Failed to start background retrain thread: {e}")

            return jsonify({
                'success': True,
                'message': f'Successfully processed {processed_count} transactions; model retrain started in background',
                'processed_count': processed_count
            })
        
        except Exception as e:
            app.logger.error(f'CSV upload error: {str(e)}')
            return jsonify({'error': 'Failed to process CSV file'}), 500

    # Dashboard API endpoints
    @app.route('/api/dashboard_stats')
    def api_dashboard_stats():
        try:
            conn = get_conn()
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Get total transactions
            cursor.execute('SELECT COUNT(*) as count FROM transactions')
            total_transactions = cursor.fetchone()['count']
            
            # Get total spent
            cursor.execute('SELECT SUM(amount) as total FROM transactions WHERE amount IS NOT NULL')
            total_spent = cursor.fetchone()['total'] or 0
            
            # Get categories count
            cursor.execute('SELECT COUNT(DISTINCT category) as count FROM transactions WHERE category IS NOT NULL')
            categories_count = cursor.fetchone()['count']
            
            # Get payment methods count
            cursor.execute('SELECT COUNT(DISTINCT payment_method) as count FROM transactions WHERE payment_method IS NOT NULL')
            payment_methods_count = cursor.fetchone()['count']
            
            conn.close()
            
            return jsonify({
                'success': True,
                'total_transactions': total_transactions,
                'total_spent': total_spent,
                'categories_count': categories_count,
                'payment_methods_count': payment_methods_count
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    @app.route('/api/monthly_spending')
    def api_monthly_spending():
        try:
            data = get_monthly_spending()
            return jsonify({
                'success': True,
                'data': data
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    @app.route('/api/spending_by_category')
    def api_spending_by_category():
        try:
            data = get_spending_by_category()
            return jsonify({
                'success': True,
                'data': data
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    @app.route('/api/payment_method_distribution')
    def api_payment_method_distribution():
        try:
            data = get_payment_method_distribution()
            return jsonify({
                'success': True,
                'data': data
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    @app.route('/api/merchant_type_distribution')
    def api_merchant_type_distribution():
        try:
            data = get_merchant_type_distribution()
            return jsonify({
                'success': True,
                'data': data
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    @app.route('/api/daily_spending_pattern')
    def api_daily_spending_pattern():
        try:
            data = get_daily_spending_pattern()
            return jsonify({
                'success': True,
                'data': data
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    @app.route('/api/category_wise_monthly_spending')
    def api_category_wise_monthly_spending():
        try:
            data = get_category_wise_monthly_spending()
            return jsonify({
                'success': True,
                'data': data
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    # Clear all data endpoint
    @app.route('/api/clear_data', methods=['POST'])
    def clear_data():
        try:
            conn = get_conn()
            cursor = conn.cursor()
            
            # Clear all data from transactions and predictions tables
            cursor.execute('DELETE FROM transactions')
            cursor.execute('DELETE FROM predictions')
            
            conn.commit()
            conn.close()
            
            return jsonify({
                'success': True,
                'message': 'All data cleared successfully'
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    return app
