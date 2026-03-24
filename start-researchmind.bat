@echo off
echo Starting ResearchMind AI...

echo.
echo [1/3] Starting Ollama with Intel GPU...
start "Ollama" cmd /k "cd /d C:\Users\shara\Downloads\code_10032026\backend\software\ollama-ipex-llm-2.3.0b20250725-win && ollama-serve.bat"

timeout /t 5

echo.
echo [2/3] Starting Docker services...
docker-compose up --build -d

timeout /t 10

echo.
echo [3/3] ResearchMind AI is ready!
echo.
echo API:      http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo UI:       http://localhost:8501
echo.
pause