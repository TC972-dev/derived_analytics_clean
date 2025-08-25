@echo off
echo 🎯 Derived Analytics Stockbot - Development Mode
echo ==================================================

REM Check if virtual environment exists
if not exist ".venv\Scripts\activate.bat" (
    echo ❌ Virtual environment not found. Please run: python -m venv .venv
    pause
    exit /b 1
)

REM Activate virtual environment
echo 🔧 Activating virtual environment...
call .venv\Scripts\activate.bat

REM Check if dependencies are installed
echo 📦 Checking dependencies...
python -c "import fastapi, groq" 2>nul
if errorlevel 1 (
    echo ❌ Dependencies not installed. Installing now...
    pip install -r requirements.txt
)

REM Start backend server
echo 🚀 Starting FastAPI backend...
start "FastAPI Backend" cmd /k "python -m uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload"

REM Wait for backend to start
timeout /t 3 /nobreak >nul

REM Start frontend server
echo 🚀 Starting React frontend...
cd frontend
start "React Frontend" cmd /k "npm run dev"
cd ..

echo ✅ Development servers started!
echo 🌐 Backend:  http://localhost:8000
echo 🌐 Frontend: http://localhost:5173
echo 📊 API Docs: http://localhost:8000/docs
echo ==================================================
echo Press any key to open the dashboard in your browser...
pause >nul

REM Open browser
start http://localhost:5173

echo 🎉 Stockbot Dashboard opened in your browser!
echo Press any key to exit...
pause >nul
