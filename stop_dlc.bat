@echo off
setlocal

REM ====== FAILSAFE: STOP THE ANALYSIS ======
REM Kills any running DeepLabCut analysis started by run_dlc.bat
REM (the python process running run_dlc.py), plus everything it started.
REM The scheduled task itself stays registered - the next run_dlc.bat
REM simply triggers it again.

powershell -NoProfile -Command "$p = Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*run_dlc.py*' }; if ($p) { $p | ForEach-Object { Write-Host ('Stopping PID ' + $_.ProcessId); taskkill /F /T /PID $_.ProcessId } } else { Write-Host 'No running DLC analysis found.' }"
