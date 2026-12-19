@echo off
setlocal
cd /d "%~dp0"

set "PY=%~dp0.venv\Scripts\python.exe"
set "REQ=%~dp0requirements.txt"

if not exist "%PY%" goto :create_venv

"%PY%" -c "import pygame, pytmx" >nul 2>nul
if errorlevel 1 goto :install_deps
echo [2/3] Dependencies OK
goto :run_game

:create_venv
echo [1/3] Creating virtual environment .venv ...
where py >nul 2>nul
if errorlevel 1 (
    python -m venv "%~dp0.venv"
) else (
    py -3 -m venv "%~dp0.venv"
)
if not exist "%PY%" goto :no_python

:install_deps
echo [2/3] Installing dependencies from requirements.txt ...
"%PY%" -m pip install --upgrade pip >nul 2>nul
"%PY%" -m pip install -r "%REQ%"
if errorlevel 1 goto :deps_failed

:run_game
echo [3/3] Starting HunterRunnir...
echo.
"%PY%" "%~dp0game\main.py"
if errorlevel 1 goto :game_failed
goto :eof

:no_python
echo.
echo ERROR: could not create .venv.
echo Check that Python is installed and available in PATH.
echo.
pause
exit /b 1

:deps_failed
echo.
echo ERROR: could not install dependencies from requirements.txt
echo.
pause
exit /b 1

:game_failed
echo.
echo The game exited with an error. Exit code: %errorlevel%
echo.
pause
exit /b 1
