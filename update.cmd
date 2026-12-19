@echo off
rem Refresh repository-owned components and diagnose the result.
rem Usage: update.cmd [-Target <config-dir>] [-Live]
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\maintenance.ps1" -Action update %*
exit /b %ERRORLEVEL%
