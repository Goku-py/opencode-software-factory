@echo off
python "%~dp0scripts\install.py" --global --rollback %*
exit /b %errorlevel%
