@echo off
rem Removes the evening update that auto_update_on.bat created.
schtasks /Delete /TN "Fill Up or Wait" /F
pause
