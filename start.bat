@echo off
rem Start the whole HR Lab on Windows: double-click this file
cd /d "%~dp0"
docker info >nul 2>&1
if errorlevel 1 (
  echo Please open Docker Desktop first, then run this file again.
  pause
  exit /b 1
)
docker image inspect hr-lab-hr-database hr-lab-hr-documents >nul 2>&1
if errorlevel 1 goto firstrun
docker volume inspect hr-lab_hr_ollama_data >nul 2>&1
if errorlevel 1 goto firstrun
echo Starting HR Lab...
goto startlab
:firstrun
echo Starting HR Lab for the first time. This takes 5-30 minutes, about 6 GB to download. Keep this window open.
:startlab
docker compose up -d --build
if errorlevel 1 (
  echo.
  echo HR Lab did not start. Take a screenshot of this window and send it to the instructor.
  pause
  exit /b 1
)
echo.
docker compose ps
echo.
echo Ready:
echo   hr-database  http://localhost:9000/mcp
echo   hr-documents http://localhost:8000/mcp
echo Next: double-click connect-claude.bat to connect Claude Desktop.
pause
