@REM @echo off
@REM echo ================================
@REM echo    ResearchMind AI Launcher
@REM echo ================================
@REM echo.
@REM echo [1] Start LOCAL (no Docker)
@REM echo [2] Start DOCKER (production)
@REM echo.
@REM set /p choice="Choose option (1 or 2): "

@REM if "%choice%"=="1" goto LOCAL
@REM if "%choice%"=="2" goto DOCKER

@REM :LOCAL
@REM echo.
@REM echo Starting in LOCAL mode...
@REM start "Ollama" cmd /k "cd /d C:\Users\shara\Downloads\code_10032026\backend\software\ollama-ipex-llm-2.3.0b20250725-win && ollama-serve.bat"
@REM timeout /t 5
@REM start "FastAPI" cmd /k "cd /d C:\researchmind-AI && venv\Scripts\activate && uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload"
@REM timeout /t 5
@REM start "Streamlit" cmd /k "cd /d C:\researchmind-AI && venv\Scripts\activate && streamlit run ui/streamlit_app.py"
@REM echo.
@REM echo LOCAL mode started!
@REM echo API: http://localhost:8000
@REM echo UI:  http://localhost:8501
@REM goto END

@REM :DOCKER
@REM echo.
@REM echo Starting in DOCKER mode...
@REM start "Ollama" cmd /k "cd /d C:\Users\shara\Downloads\code_10032026\backend\software\ollama-ipex-llm-2.3.0b20250725-win && ollama-serve.bat"
@REM timeout /t 5
@REM cd /d C:\researchmind-AI
@REM docker-compose up --build -d
@REM echo.
@REM echo DOCKER mode started!
@REM echo API: http://localhost:8000
@REM echo UI:  http://localhost:8501
@REM echo ChromaDB: http://localhost:8002
@REM goto END

@REM :END
@REM echo.
@REM pause



@echo off
echo ================================
echo    ResearchMind AI - Local Mode
echo ================================

echo.
echo [1/3] Starting Ollama with Intel GPU...
start "Ollama" cmd /k "cd /d C:\Users\shara\Downloads\code_10032026\backend\software\ollama-ipex-llm-2.3.0b20250725-win && ollama-serve.bat"

timeout /t 8

echo [2/3] Starting FastAPI...
start "FastAPI" cmd /k "cd /d C:\researchmind-AI && venv\Scripts\activate && uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload"

timeout /t 5

echo [3/3] Starting Streamlit...
start "Streamlit" cmd /k "cd /d C:\researchmind-AI && venv\Scripts\activate && streamlit run ui/streamlit_app.py"

echo.
echo ================================
echo  All services started!
echo  API:  http://localhost:8000
echo  Docs: http://localhost:8000/docs
echo  UI:   http://localhost:8501
echo ================================
pause