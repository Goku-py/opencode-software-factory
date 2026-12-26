@echo off
python "%~dp0..\install.py" --global --doctor %*
exit /b %errorlevel%
