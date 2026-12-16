# Roll back a V19 install in a target OpenCode config dir.
param([string]$Target, [string]$Backup, [switch]$DryRun)
$ErrorActionPreference = 'Stop'
if (-not $Target) { throw "Usage: .\scripts\rollback.ps1 -Target <config-dir> [-Backup <stamp>] [-DryRun]" }
$py = (Get-Command python -ErrorAction SilentlyContinue).Source
if (-not $py) { $py = (Get-Command py -ErrorAction SilentlyContinue).Source }
if (-not $py) { throw "python not found on PATH" }
$argsList = @("$PSScriptRoot\rollback.py", "--target", $Target)
if ($Backup) { $argsList += @("--backup", $Backup) }
if ($DryRun) { $argsList += "--dry-run" }
& $py @argsList
exit $LASTEXITCODE
