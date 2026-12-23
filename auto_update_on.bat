@echo off
rem Makes Windows refresh the forecast every evening, with no window and no clicks.
cd /d "%~dp0"
set "HERE=%~dp0"
if not exist ".venv\Scripts\pythonw.exe" (
  echo Run run_demo.bat once first, then run this again.
  pause
  exit /b 1
)
powershell -NoProfile -Command "$ErrorActionPreference = 'Stop'; $here = $env:HERE.TrimEnd('\'); $run = New-ScheduledTaskAction -Execute (Join-Path $here '.venv\Scripts\pythonw.exe') -Argument '-m src.predict' -WorkingDirectory $here; $when = @((New-ScheduledTaskTrigger -Daily -At '20:17'), (New-ScheduledTaskTrigger -Daily -At '22:47')); $how = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 30); Register-ScheduledTask -TaskName 'Fill Up or Wait' -Action $run -Trigger $when -Settings $how -Force | Out-Null; Start-ScheduledTask -TaskName 'Fill Up or Wait'"
if errorlevel 1 (
  echo.
  echo Something failed. Take a screenshot of this window and send it to Claude.
  pause
  exit /b 1
)
echo Done. The forecast now updates itself at 8:17 PM and 10:47 PM.
echo If the computer is off then, it catches up when you turn it back on.
echo The first update is running now and takes about a minute.
echo To stop it, run auto_update_off.bat.
pause
