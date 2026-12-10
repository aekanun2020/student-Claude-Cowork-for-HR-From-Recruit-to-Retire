@echo off
rem Connect Claude Desktop to the HR Lab on Windows: double-click this file
cd /d "%~dp0"
where node >nul 2>&1
if errorlevel 1 (
  echo Node.js was not found. Install the LTS version from https://nodejs.org/ then run this file again.
  pause
  exit /b 1
)
node tools\connect-claude.js %*
echo.
pause
