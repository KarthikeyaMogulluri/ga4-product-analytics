@echo off
rem Double-click: (first run) set up + sign in to Google, then extract, analyse and open the memo and dashboard.
cd /d "%~dp0"
echo ==============================================
echo  GA4 product analytics
echo ==============================================
if exist ".venv\Scripts\python.exe" goto :have_env
echo First run: setting up Python environment...
python -m venv .venv || goto :fail
".venv\Scripts\python.exe" -m pip install -q -e ".[bigquery,dev]" || goto :fail
:have_env
if exist "data\sessions.parquet" goto :report
if exist ".secrets\gcp_user_credentials.json" goto :extract
rem Read the project id outside any ( ) block, so %PROJECT% expands after it is typed.
set /p PROJECT=Google Cloud project id for BigQuery: 
".venv\Scripts\python.exe" -m ga4 login --project %PROJECT% || goto :fail
:extract
".venv\Scripts\python.exe" -m ga4 extract || goto :fail
:report
".venv\Scripts\python.exe" -m ga4 report || goto :fail
start "" "reports\dashboard.html"
start "" notepad "reports\memo.md"
exit /b 0
:fail
echo.
echo Something failed - read the messages above.
pause
exit /b 1
