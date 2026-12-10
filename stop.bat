@echo off
rem Stop the HR Lab and keep its data
cd /d "%~dp0"
docker compose stop
pause
