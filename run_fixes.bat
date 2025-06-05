@echo off
echo 🔧 Running Production Fixes
echo ==========================

echo 1. Setting up game types...
python manage.py setup_games

echo.
echo 2. Fixing signup bonuses...
python manage.py fix_signup_bonuses

echo.
echo 3. Enabling token discounts...
python manage.py enable_token_discounts

echo.
echo 4. Running comprehensive fix script...
python fix_production_issues.py

echo.
echo 5. Testing functionality...
python test_production_functionality.py

echo.
echo ✅ All fixes completed!
pause
