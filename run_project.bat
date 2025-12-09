@echo off
REM Batch file to run the Personal Finance Categorizer project with proper Spark configuration

TITLE Personal Finance Categorizer - Spark Enabled

echo ========================================
echo Personal Finance Categorizer with Spark
echo ========================================

echo.
echo Checking system requirements...

echo 1. Checking Java installation...
java -version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Java is not installed or not in PATH
    echo Please install Java 8 or higher
    pause
    exit /b 1
) else (
    for /f "tokens=*" %%i in ('java -version 2^>^&1 ^| findstr "version"') do set JAVA_VERSION=%%i
    echo    OK - %JAVA_VERSION%
)

echo 2. Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.7 or higher
    pause
    exit /b 1
) else (
    for /f "tokens=*" %%i in ('python --version') do set PYTHON_VERSION=%%i
    echo    OK - %PYTHON_VERSION%
)

echo 3. Checking PySpark installation...
python -c "import pyspark; print('PySpark version:', pyspark.__version__)" >nul 2>&1
if errorlevel 1 (
    echo ERROR: PySpark not found
    echo Please install PySpark with: pip install pyspark
    pause
    exit /b 1
) else (
    for /f "tokens=*" %%i in ('python -c "import pyspark; print(pyspark.__version__)"') do set PYSPARK_VERSION=%%i
    echo    OK - PySpark %PYSPARK_VERSION%
)

echo.
echo Setting up environment variables for Spark...
set SPARK_LOCAL_IP=127.0.0.1
set PYTHONIOENCODING=utf-8
set SPARK_LAUNCHER_DEBUG=0

REM Activate virtual environment if it exists
if exist ".venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call .venv\Scripts\activate.bat
)

REM Create necessary directories
if not exist "spark-warehouse" mkdir spark-warehouse
if not exist "data" mkdir data

REM Run the main application
echo.
echo ========================================
echo Starting the application...
echo ========================================
echo.
echo Application URLs:
echo   Web Interface: http://localhost:5000
echo   Spark UI:      http://localhost:4040 (will be available after Spark initialization)
echo.
echo To stop the application, press CTRL+C
echo.
python main.py

echo.
echo Application finished.
pause