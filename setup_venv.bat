@echo off
echo ========================================
echo MCP Ingestion Server Setup
echo ========================================
echo.

REM Navigate to E:\recent directory
cd /d E:\recent

REM Check if directory exists, if not create it
if not exist "E:\recent" (
    echo Creating E:\recent directory...
    mkdir E:\recent
)

REM Create project directory
if not exist "mcp-ingestion-server" (
    echo Creating project directory...
    mkdir mcp-ingestion-server
)

cd mcp-ingestion-server

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install requirements
echo Installing dependencies...
pip install -r requirements.txt

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo To activate the environment, run:
echo   cd E:\recent\mcp-ingestion-server
echo   venv\Scripts\activate.bat
echo.
echo To start Milvus (Docker required):
echo   docker run -d --name milvus -p 19530:19530 -p 9091:9091 milvusdb/milvus:latest
echo.
echo To run the MCP server:
echo   python server/mcp_server.py
echo.
echo To run the frontend:
echo   python frontend/app.py
echo.
pause
