@echo off
setlocal

REM ====== FAILSAFE: STOP THE ANALYSIS ======
REM Kills a running DeepLabCut analysis (the python process running
REM run_dlc.py), for example from a second SSH session. The analysis can
REM also be stopped with Ctrl+C in the session that runs it.

powershell -NoProfile -Command "$p = Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*run_dlc.py*' }; if ($p) { $p | ForEach-Object { Write-Host ('Stopping PID ' + $_.ProcessId); taskkill /F /T /PID $_.ProcessId } } else { Write-Host 'No running DLC analysis found.' }"
