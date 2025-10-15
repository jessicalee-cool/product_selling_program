@echo off
echo Installing Selenium and Chrome Driver...

pip install selenium webdriver-manager

echo.
echo Installation complete!
echo.
echo Testing browser automation...
python browser_automation.py test

pause
