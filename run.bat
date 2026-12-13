@echo off
REM Update the index with any new PDFs, then start chatting.
cd /d "%~dp0"
call .venv\Scripts\activate.bat
python ingest.py
python chat.py
pause
