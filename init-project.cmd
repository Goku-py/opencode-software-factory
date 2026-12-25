@echo off
setlocal
set "target=%~1"
if not defined target exit /b 2
if "%target:~0,1%"=="-" exit /b 2
python "%~dp0scripts\install.py" %*
exit /b %errorlevel%
