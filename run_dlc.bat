@echo off
setlocal

REM ==> MAP THE NETWORK SHARE <==
REM If the videos are on a network share, remove the "REM " prefix from the
REM next two lines and fill in your server, user and password. This caches
REM the share credentials for this SSH session, so config.json can use UNC
REM paths (//server/share/...). The scheduled task does the same mapping for
REM its own session - see the README. Keep real values only in your local
REM copy - never commit them.
REM net use \\server\share /delete >nul 2>&1
REM net use \\server\share /user:USERNAME PASSWORD /persistent:no >nul 2>&1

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
