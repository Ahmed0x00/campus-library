@echo off
color 0A
echo =======================================================
echo     Campus Library Registry - Automated Setup Tool
echo =======================================================
echo.
echo All detailed output is being saved to "setup_log.txt" for debugging.
echo. > setup_log.txt

echo [1/8] Installing local blockchain (ganache)...
call npm install -g ganache >> setup_log.txt 2>&1
if %ERRORLEVEL% NEQ 0 (
    color 0C
    echo [ERROR] Failed to install Ganache. Make sure Node.js is installed. See setup_log.txt.
    pause
    exit /b
)

echo [2/8] Creating Python virtual environment...
python -m venv venv >> setup_log.txt 2>&1
if %ERRORLEVEL% NEQ 0 (
    color 0C
    echo [ERROR] Failed to create virtual environment. Make sure Python is installed and added to PATH. See setup_log.txt.
    pause
    exit /b
)

echo [3/8] Activating virtual environment and installing dependencies...
call venv\Scripts\activate.bat
pip install -r requirements.txt >> setup_log.txt 2>&1
if %ERRORLEVEL% NEQ 0 (
    color 0C
    echo [ERROR] Failed to install dependencies. See setup_log.txt for exact errors.
    pause
    exit /b
)

echo [4/8] Launching Ganache blockchain in the background...
start "Ganache Blockchain" cmd /k "echo Blockchain is running! Logs are being saved to ganache_log.txt... & ganache --port 8545 > ganache_log.txt 2>&1"
echo Waiting 5 seconds for blockchain to initialize...
timeout /t 5 /nobreak > nul

echo [5/8] Setting up environment variables...
echo f | xcopy /y .env.example .env >> setup_log.txt 2>&1

echo [6/8] Compiling and Deploying Smart Contracts (This may take a minute)...
python scripts\compile_export_abi.py >> setup_log.txt 2>&1
if %ERRORLEVEL% NEQ 0 (
    color 0C
    echo [ERROR] Failed to compile contracts. See setup_log.txt.
    pause
    exit /b
)

python scripts\deploy.py >> setup_log.txt 2>&1
if %ERRORLEVEL% NEQ 0 (
    color 0C
    echo [ERROR] Failed to deploy contracts. See setup_log.txt.
    pause
    exit /b
)

python scripts\seed_fake_books.py >> setup_log.txt 2>&1

echo [7/8] Starting the Flask Web Server...
start "Flask Web Server" cmd /k "echo Web Server is running! Logs are being saved to server_log.txt... & venv\Scripts\activate.bat & python server.py > server_log.txt 2>&1"
echo Waiting 5 seconds for server to start...
timeout /t 5 /nobreak > nul

echo [8/8] Testing server connection (http://localhost:5000)...
curl -s -f http://localhost:5000/api/status >> setup_log.txt 2>&1
if %ERRORLEVEL% NEQ 0 (
    color 0C
    echo.
    echo [CRITICAL ERROR] The test failed! The server is NOT responding on localhost:5000.
    echo Please check "setup_log.txt", "ganache_log.txt", and "server_log.txt" to see what broke.
    pause
    exit /b
)

echo.
echo ==========================================================
echo SUCCESS! The Campus Library Registry is now fully running.
echo ==========================================================
echo Opening http://localhost:5000 in your web browser...
start http://localhost:5000

echo.
echo Press any key to exit this setup window (the server windows will stay open).
pause > nul
