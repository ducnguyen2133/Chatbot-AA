@echo off
echo Starting Rasa servers and web interface...

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Start Rasa Action Server
start cmd /k "rasa run actions"

REM Wait for action server to start
timeout /t 5

REM Start Rasa Main Server
start cmd /k "rasa run --enable-api --cors "*" --debug"

REM Wait for Rasa server to start
timeout /t 5

REM Start Python HTTP Server for web interface
start cmd /k "python -m http.server 8000"

echo Servers are starting...
echo.
echo Access the web interface at: http://localhost:8000/web/index.html
echo Rasa server is running at: http://localhost:5005
echo Action server is running at: http://localhost:5055
echo.
echo Press any key to stop all servers...
pause
taskkill /F /IM python.exe 