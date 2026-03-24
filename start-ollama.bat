@echo off
setlocal
set OLLAMA_NUM_GPU=999
set no_proxy=localhost,127.0.0.1
set ZES_ENABLE_SYSMAN=1
set OLLAMA_KEEP_ALIVE=10m
set OLLAMA_NUM_PARALLEL=2
set OLLAMA_HOST=127.0.0.1:11434
set OLLAMA_INTEL_GPU=true
set SYCL_CACHE_PERSISTENT=1

cd /d "C:\Users\shara\Downloads\code_10032026\backend\software\ollama-ipex-llm-2.3.0b20250725-win" && ollama.exe serve