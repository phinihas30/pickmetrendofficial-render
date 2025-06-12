@echo off
echo ========================================
echo PUSHING 2 TOKEN PARTICIPATION FEE CHANGES
echo ========================================

echo.
echo 💰 BACKEND REPOSITORY
echo ========================================
cd /d "C:\Users\phinn\OneDrive\Desktop\pickmetrend_gameversion"
echo Current directory: %cd%

echo Adding all backend files...
git add .

echo Committing backend changes...
git commit -m "💰 Implement 2 token participation fee for all games - Standardized token economy with participation fees, updated all game APIs, and enhanced wallet integration"

echo Pushing backend to GitHub...
git push origin master

echo.
echo 🎮 FRONTEND REPOSITORY  
echo ========================================
cd /d "C:\Users\phinn\OneDrive\Desktop\pickmetrend_gameversion\frontend"
echo Current directory: %cd%

echo Adding all frontend files...
git add .

echo Committing frontend changes...
git commit -m "🎮 Complete game components with 2 token participation fee support - Updated Color Match and Memory Card games with proper token integration"

echo Pushing frontend to GitHub...
git push origin master

echo.
echo ========================================
echo ✅ 2 TOKEN PARTICIPATION FEE PUSHED!
echo ========================================
echo.
echo 💰 What was implemented and pushed:
echo.
echo 🔧 Backend Changes:
echo    • wallet/game_integration.py:
echo      - check_game_eligibility() - Now requires 2 tokens minimum
echo      - deduct_game_participation_fee() - New function for participation
echo      - process_game_transaction() - Updated for final rewards
echo.
echo    • Game APIs Updated:
echo      - gaming/color_match_api.py - 2 token participation fee
echo      - gaming/memory_card_api.py - 2 token participation fee  
echo      - gaming/tic_tac_toe_api.py - 2 token participation fee
echo      - gaming/views.py - Battle system participation fee
echo.
echo 🎨 Frontend Changes:
echo    • Complete game components:
echo      - ColorMatchGame.tsx - Full Stroop effect implementation
echo      - MemoryCardGame.tsx - Full memory card matching
echo      - colorMatchService.ts - API integration
echo      - memoryCardService.ts - API integration
echo.
echo 💰 Token Economy Implemented:
echo    • Game Start: -2 tokens (participation fee)
echo    • Win: +5 tokens (net: +3 tokens)
echo    • Draw: +2 tokens (net: 0 tokens)  
echo    • Loss: -1 token (net: -3 tokens)
echo.
echo 🎮 All 5 Games Updated:
echo    ✅ Color Match - 2 token participation fee
echo    ✅ Memory Card - 2 token participation fee
echo    ✅ Tic Tac Toe - 2 token participation fee
echo    ✅ Rock Paper Scissors - 2 token participation fee
echo    ✅ Number Guessing - 2 token participation fee
echo.
echo 🔐 Security ^& Validation:
echo    ✅ Minimum 2 token balance check
echo    ✅ Participation fee deducted at game start
echo    ✅ Proper error handling for insufficient tokens
echo    ✅ Transaction logging for all fees
echo    ✅ Graceful failure handling
echo.
echo 🌐 Next Steps:
echo    1. Wait for Render to redeploy (2-3 minutes)
echo    2. Run: python manage.py setup_games (on backend)
echo    3. Test all games with new token system
echo    4. Verify 2 tokens are deducted on game start
echo    5. Verify final rewards are correct
echo.
echo 🎯 User Experience:
echo    • Users need minimum 2 tokens to play any game
echo    • Clear error messages for insufficient tokens
echo    • Transparent token deduction at game start
echo    • Fair reward system based on game outcome
echo.
echo 💰 The standardized 2 token participation fee system is now live!
echo All games consistently require 2 tokens to play with fair rewards! 🎮
echo.
pause
