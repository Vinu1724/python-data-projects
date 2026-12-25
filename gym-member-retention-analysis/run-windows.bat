@echo off
cd /d %~dp0
echo Installing required libraries (first time only)...
py -m pip install pandas numpy matplotlib
echo.
echo Running project...
py main.py
echo.
pause
