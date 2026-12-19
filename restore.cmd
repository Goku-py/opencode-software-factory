@echo off
rem Restore a selected backup (hash-verified) after saving the current configuration.
rem Usage: restore.cmd            (lists backups)
rem        restore.cmd -Stamp <backup-name> [-Target <config-dir>] [-BackupRoot <dir>] [-Live]
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\maintenance.ps1" -Action restore %*
exit /b %ERRORLEVEL%
