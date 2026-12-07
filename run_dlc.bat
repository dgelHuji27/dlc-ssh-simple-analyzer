@echo off
setlocal

REM ==> MAP A DRIVE <==
REM If the videos are on a network drive that is not yet mapped in this SSH
REM session, remove the "REM " prefix from the next two lines and fill in
REM your share, password and user. Keep your real values only in your
REM local copy - never commit them.
REM net use Z: /delete >nul 2>&1
REM net use Z: \\server\share PASSWORD /user:USERNAME /persistent:no >nul 2>&1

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
