@echo off
REM Windows batch file to run sbConnect GUI with venv Python
cd /d %~dp0
set VENV_PY=.\.venv\Scripts\python.exe
if exist %VENV_PY% (
	%VENV_PY% index.py
) else (
	echo [ERROR] .venv Python not found. Please create the virtual environment.
	pause
)
