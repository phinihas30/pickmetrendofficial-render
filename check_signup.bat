@echo off
echo 🔍 Checking Signup and Login System
echo ===================================

python verify_signup_login.py

echo.
echo 🔧 If issues found, run:
echo    python fix_production_issues.py
echo.
pause
