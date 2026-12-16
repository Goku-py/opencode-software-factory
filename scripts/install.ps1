# Install V19 factory into a target OpenCode config dir (default: dry-run requires -Target).
param([string]$Target, [switch]$DryRun)
$ErrorActionPreference = 'Stop'
if (-not $Target) { throw "Usage: .\scripts\install.ps1 -Target <config-dir> [-DryRun]" }
$py = (Get-Command python -ErrorAction SilentlyContinue).Source
if (-not $py) { $py = (Get-Command py -ErrorAction SilentlyContinue).Source }
if (-not $py) { throw "python not found on PATH" }
$argsList = @("$PSScriptRoot\install.py", "--target", $Target)
if ($DryRun) { $argsList += "--dry-run" }
& $py @argsList
exit $LASTEXITCODE
