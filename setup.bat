@echo off
REM One-time setup: create a virtual environment and install packages.
cd /d "%~dp0"
python -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
ollama pull nomic-embed-text
echo.
echo Setup done. Put your PDFs in data\pdfs, then run:  run.bat
pause
