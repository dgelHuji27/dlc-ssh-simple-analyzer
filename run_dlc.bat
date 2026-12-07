@echo off
setlocal

REM ====== EDIT THESE ======
set "CONDA_BAT=C:\ProgramData\Anaconda3\condabin\conda.bat"
set "ENV_NAME=deeplabcut"
set "PY_SCRIPT=%~dp0run_dlc.py"
REM ========================

call "%CONDA_BAT%" activate "%ENV_NAME%"
if errorlevel 1 (
    echo Failed to activate conda env: %ENV_NAME%
    exit /b 1
)

REM No arguments needed: the script reads config.json sitting next to it.
REM No pause here on purpose: an SSH session must never get stuck waiting for a keypress.
python "%PY_SCRIPT%" %*
exit /b %ERRORLEVEL%
