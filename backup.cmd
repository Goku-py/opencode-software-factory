@echo off
rem Create a timestamped private backup of the current OpenCode configuration.
rem Usage: backup.cmd [-Target <config-dir>] [-Stamp <name>] [-BackupRoot <dir>] [-Retention <n>]
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\maintenance.ps1" -Action backup %*
exit /b %ERRORLEVEL%
