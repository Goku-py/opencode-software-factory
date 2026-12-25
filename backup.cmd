@echo off
python "%~dp0scripts\install.py" --global --backup %*
exit /b %errorlevel%
