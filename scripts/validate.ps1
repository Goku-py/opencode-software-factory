# Run repo validation (optionally with live opencode agent discovery).
param([switch]$AgentsLive)
$ErrorActionPreference = 'Stop'
$py = (Get-Command python -ErrorAction SilentlyContinue).Source
if (-not $py) { $py = (Get-Command py -ErrorAction SilentlyContinue).Source }
if (-not $py) { throw "python not found on PATH" }
$argsList = @("$PSScriptRoot\validate.py")
if ($AgentsLive) { $argsList += "--agents-live" }
& $py @argsList
exit $LASTEXITCODE
