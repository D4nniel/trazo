@echo off
setlocal
cd /d "%~dp0"
set "py=python"
if exist ".venv\Scripts\python.exe" set "py=.venv\Scripts\python.exe"
"%py%" -m trazo studio
if errorlevel 1 (
  echo Comprueba la instalacion siguiendo README.md
  pause
)
