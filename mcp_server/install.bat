@echo off
REM Installation script for Error Boundaries MCP Server
REM Run this from the mcp_server directory

echo ================================================
echo Error Boundaries MCP Server Installation
echo ================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python 3.11 or higher.
    pause
    exit /b 1
)

echo Python found:
python --version
echo.

REM Install dependencies
echo Installing dependencies...
echo.
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo ERROR: Failed to install dependencies.
    pause
    exit /b 1
)

echo.
echo ================================================
echo Installation complete!
echo ================================================
echo.
echo Next steps:
echo 1. Configure Claude Code (see QUICKSTART.md)
echo 2. Integrate with game engine (see integration_example.py)
echo 3. Test the server (python server.py)
echo.
echo For help, see README.md
echo.
pause
