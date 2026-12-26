@echo off
python "%~dp0v25\factory.py" install %*
exit /b %errorlevel%
