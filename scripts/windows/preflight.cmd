@echo off
python "%~dp0..\preflight.py" %*
exit /b %errorlevel%
