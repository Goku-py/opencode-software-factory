@echo off
python "%~dp0..\install.py" --global %*
exit /b %errorlevel%
