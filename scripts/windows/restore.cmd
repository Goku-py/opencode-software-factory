@echo off
python "%~dp0..\install.py" --global --rollback %*
exit /b %errorlevel%
