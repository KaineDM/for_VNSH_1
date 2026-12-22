@echo off
cd /d "%~dp0"
docker compose down
if errorlevel 1 (
  echo Could not stop the project. Check that Docker Desktop is running.
  pause
  exit /b 1
)
echo Project stopped. PostgreSQL data is preserved.
