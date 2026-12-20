@echo off
rem Initialize a project with the V20 project-level OpenCode configuration.
rem Usage: init-project.cmd [-ProjectPath <dir>] [-Force]
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\maintenance.ps1" -Action init-project %*
exit /b %ERRORLEVEL%
