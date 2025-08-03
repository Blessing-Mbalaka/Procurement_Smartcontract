@echo off
echo Building executable...

REM Install requirements
pip install -r requirements.txt

REM Create executable
pyinstaller --onefile ^
    --add-data "my_hardhat_project/artifacts;artifacts" ^
    --add-data "my_hardhat_project/contracts;contracts" ^
    --add-data "my_hardhat_project/scripts;scripts" ^
    --add-data "my_hardhat_project/hardhat.config.js;." ^
    --name BidSystem ^
    --icon=icon.ico ^
    application.py

echo.
echo ✅ Build complete!

REM Open the dist folder where the .exe is located
start "" "dist"

REM Optional: Pause so the window doesn’t close immediately
pause
