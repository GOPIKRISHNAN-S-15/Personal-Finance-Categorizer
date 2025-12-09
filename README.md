# Personal Finance Categorizer

This is a sample full-stack data science app using Flask, SQLite and PySpark.

Quick start (Windows / PowerShell):

1. Create a virtualenv and install requirements:

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Run the app:

```powershell
python main.py
```

3. Visit http://localhost:5000 and Spark UI at http://localhost:4040.

Notes:
- Saves logs to `logs/` and models to `models/`.
- The app will attempt to start a lightweight seed model on first run.
