@echo off
rem One-command installer for the portable OpenCode environment (Windows).
rem Usage: install.cmd [-DryRun] [-SkipDependencies] [-NoConfigMerge] [-Replace] [-Live] [-StrictDoctor] [-Target <config-dir>] [-Profile AUTO|CORE|FULL]
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\bootstrap.ps1" %*
exit /b %ERRORLEVEL%
