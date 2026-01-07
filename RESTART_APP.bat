@echo off
echo ========================================
echo  Restarting Air Quality Monitoring App
echo ========================================
echo.
echo Starting Backend Server...
start "Backend Server" powershell -NoExit -Command "$env:Path = [System.Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [System.Environment]::GetEnvironmentVariable('Path','User'); cd '%~dp0backend'; python app.py"

echo.
echo Waiting 5 seconds for backend to initialize...
timeout /t 5 /nobreak >nul

echo.
echo Starting Frontend Server...
start "Frontend Server" powershell -NoExit -Command "cd '%~dp0frontend'; npm run dev"

echo.
echo ========================================
echo  Both servers are starting!
echo ========================================
echo.
echo Backend:  http://localhost:5000
echo Frontend: http://localhost:5173
echo.
echo The servers will open in new windows.
echo You can close this window.
echo ========================================
pause
