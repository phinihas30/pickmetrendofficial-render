@echo off
echo Adding missing API files...
git add gaming/color_match_api.py gaming/memory_card_api.py
git commit -m "🔧 Add missing API files for Color Match and Memory Card games"
git push origin master
echo Done! Production deployment should work now.
pause
