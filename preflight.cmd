@echo off
python "%~dp0scripts\preflight.py" %*
exit /b %errorlevel%
