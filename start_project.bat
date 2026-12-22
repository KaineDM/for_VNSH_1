@echo off
setlocal
cd /d "%~dp0"

echo ============================================
echo   PET REGISTRY - starting local project
echo ============================================
echo.

where docker >nul 2>&1
if errorlevel 1 goto no_docker

docker info >nul 2>&1
if errorlevel 1 goto docker_not_running

echo [1/3] Starting PostgreSQL and FastAPI...
docker compose up -d --build
if errorlevel 1 goto compose_failed

echo.
echo [2/3] Waiting for API and database...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$deadline=(Get-Date).AddSeconds(90); do { try { $r=Invoke-WebRequest -UseBasicParsing 'http://127.0.0.1:8000/health' -TimeoutSec 3; if ($r.StatusCode -eq 200) { exit 0 } } catch {}; Start-Sleep -Seconds 2 } while ((Get-Date) -lt $deadline); exit 1"
if errorlevel 1 goto api_not_ready

echo.
echo [3/3] API is ready. Opening dashboard...
start "" "http://127.0.0.1:8000/dashboard"
echo.
echo Dashboard: http://127.0.0.1:8000/dashboard
echo API docs:  http://127.0.0.1:8000/docs
echo.
echo This window can now be closed. Services continue running in Docker.
exit /b 0

:no_docker
echo Docker was not found. Install and start Docker Desktop, then run this file again.
goto failed

:docker_not_running
echo Docker Desktop is installed but is not running. Start Docker Desktop and try again.
goto failed

:compose_failed
echo Failed to start containers. Check that ports 8000 and 5433 are not already in use.
echo You can inspect details with: docker compose logs

goto failed

:api_not_ready
echo API did not become ready. Diagnostic output:
docker compose ps
docker compose logs --tail=80 api db

goto failed

:failed
echo.
pause
exit /b 1
