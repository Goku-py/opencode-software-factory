@echo off
rem Capture local agent/skill/plugin improvements into this repository (never secrets).
rem Dry-run by default; add --apply to write.
rem Usage: sync.cmd [--apply] [-Source <config-dir>]
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\maintenance.ps1" -Action sync %*
exit /b %ERRORLEVEL%
