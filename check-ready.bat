@echo off
rem Pre-class readiness check for Windows: double-click this file
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "tools\check-ready.ps1"
echo.
pause
