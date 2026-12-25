@echo off
python "%~dp0scripts\install.py" --global --doctor %*
exit /b %errorlevel%
