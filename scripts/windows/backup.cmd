@echo off
python "%~dp0..\install.py" --global --backup %*
exit /b %errorlevel%
