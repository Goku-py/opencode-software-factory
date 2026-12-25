@echo off
python "%~dp0scripts\install.py" --global %*
exit /b %errorlevel%
