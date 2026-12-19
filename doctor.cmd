@echo off
rem Diagnose the installed configuration and dependencies (read-only).
rem Usage: doctor.cmd [-Target <config-dir>]
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\maintenance.ps1" -Action doctor %*
exit /b %ERRORLEVEL%
