@echo off

cd /d "C:\MyProjects\ExpenseTracker"

start "Expense Tracker Server" cmd /k "C:\Users\Tingwei\AppData\Local\Python\pythoncore-3.15-64\python.exe" finance_tracker.py

timeout /t 3 /nobreak >nul

start "" http://127.0.0.1:5000

exit