# Maintenance dispatcher for the portable OpenCode environment (invoked by root .cmd files).
# Actions: update | backup | restore | sync | doctor | init-project
param(
  [Parameter(Mandatory = $true)]
  [ValidateSet('update', 'backup', 'restore', 'sync', 'doctor', 'init-project')]
  [string]$Action,
  [string]$Target = (Join-Path $env:USERPROFILE '.config\opencode'),
  [string]$ProjectPath = (Get-Location).Path,
  [string]$BackupRoot = (Join-Path $env:USERPROFILE 'opencode-backups'),
  [string]$Stamp,
  [string]$Source,
  [int]$Retention = 10,
  [switch]$Force,
  [switch]$Live,
  [Parameter(ValueFromRemainingArguments = $true)]$Rest
)
$ErrorActionPreference = 'Stop'
# Same PSModulePath hardening as bootstrap.ps1: PS7 modules inherited from the caller shell
# must not shadow this Windows PowerShell's core cmdlets (Get-FileHash in restore).
$ownModules = Join-Path $PSHOME 'Modules'
$env:PSModulePath = (@($ownModules) + @($env:PSModulePath -split ';' | Where-Object { $_ -and $_ -ne $ownModules })) -join ';'
$Root = Split-Path -Parent $PSScriptRoot
$py = (Get-Command python -ErrorAction SilentlyContinue)
if (-not $py) { $py = (Get-Command py -ErrorAction SilentlyContinue) }
if (-not $py) { throw 'Python 3 is required (install from https://python.org).' }

# Live-profile write protection (same rule as the installer): writes to the real
# profile require -Live; read-only actions and temporary targets do not.
$liveProfile = Join-Path $env:USERPROFILE '.config\opencode'
$targetIsLive = [IO.Path]::GetFullPath($Target).TrimEnd('\') -ieq [IO.Path]::GetFullPath($liveProfile).TrimEnd('\')
if ($targetIsLive -and -not $Live -and $Action -in @('update', 'restore')) {
  throw "Refusing to modify the live profile without -Live: $Target"
}

function Run-Py([string[]]$PyArgs) {
  & $py.Source @PyArgs
  return $LASTEXITCODE
}

function Copy-Tree([string]$From, [string]$To, [string[]]$Exclude = @()) {
  New-Item -ItemType Directory -Force -Path $To | Out-Null
  # /E copies subdirs incl. empty; never /MIR (restore must not delete user files).
  # /XJ never follows junctions; /XD $To prevents self-recursion if the destination
  # is inside the source; $Exclude skips bookkeeping dirs such as the backup manifest.
  $xd = @($To) + $Exclude
  & robocopy $From $To /E /XJ /XD @xd /NFL /NDL /NJH /NJS /NP | Out-Null
  if ($LASTEXITCODE -gt 7) { throw "robocopy failed with exit $LASTEXITCODE" }
}

switch ($Action) {
  'update' {
    if (-not (Test-Path $Target)) { throw "Target not found: $Target (run install.cmd first)" }
    & $py.Source (Join-Path $PSScriptRoot 'upgrade.py') '--target' $Target
    exit $LASTEXITCODE
  }
  'backup' {
    if (-not (Test-Path $Target)) { throw "Target not found: $Target" }
    $s = if ($Stamp) { $Stamp } else { Get-Date -Format 'yyyyMMdd-HHmmss' }
    $dest = Join-Path $BackupRoot $s
    if (Test-Path $dest) { throw "Backup already exists: $dest" }
    Copy-Tree $Target $dest
    Run-Py @((Join-Path $PSScriptRoot 'backup-config.py'), '--source', $Target, '--dest', (Join-Path $dest 'manifest')) | Out-Null
    Write-Host "Backup created: $dest"
    Write-Host 'NOTE: the backup is a private full copy and may contain credentials. Keep it outside source control.'
    if ($Retention -gt 0) {
      # Protected recovery points (pre-restore) are never pruned; keep the newest
      # $Retention ordinary backups and remove older ones.
      $all = @(Get-ChildItem $BackupRoot -Directory | Sort-Object LastWriteTimeUtc -Descending)
      $prunable = @($all | Where-Object { $_.Name -notlike 'pre-restore-*' -and $_.Name -ne $s })
      $old = @($prunable | Select-Object -Skip $Retention)
      foreach ($d in $old) { Remove-Item $d.FullName -Recurse -Force }
      Write-Host "Retention: kept newest $Retention ordinary backup(s) + $(@($all | Where-Object { $_.Name -like 'pre-restore-*' }).Count) protected recovery point(s); pruned $($old.Count)."
    }
    exit 0
  }
  'restore' {
    if (-not (Test-Path $BackupRoot)) { throw "No backups found under $BackupRoot" }
    if (-not $Stamp) {
      Write-Host "Available backups under $BackupRoot (newest first):"
      Get-ChildItem $BackupRoot -Directory | Sort-Object LastWriteTimeUtc -Descending |
        ForEach-Object { Write-Host ("  " + $_.Name) }
      Write-Host 'Rerun with: restore.cmd -Stamp <name>'
      exit 0
    }
    $src = Join-Path $BackupRoot $Stamp
    if (-not (Test-Path $src)) { throw "Backup not found: $src" }
    $manifestPath = Join-Path $src 'manifest\manifest.json'
    if (Test-Path $manifestPath) {
      $manifest = Get-Content $manifestPath -Raw | ConvertFrom-Json
      $bad = 0; $checked = 0
      foreach ($prop in $manifest.files.PSObject.Properties) {
        $rel = $prop.Name -replace '/', '\'
        $f = Join-Path $src $rel
        if (-not (Test-Path $f)) { $bad++ } else {
          $checked++
          if ((Get-FileHash $f -Algorithm SHA256).Hash.ToLowerInvariant() -ne $prop.Value) { $bad++ }
        }
      }
      Write-Host "Backup verification: $checked checked, $bad mismatched/missing"
      if ($bad -gt 0) { throw 'Backup is incomplete or corrupt; restore refused.' }
    } else {
      Write-Host 'WARNING: no manifest in this backup; only a copy restore is possible.'
    }
    $pre = Join-Path $BackupRoot ('pre-restore-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
    Copy-Tree $Target $pre
    Write-Host "Current configuration saved first: $pre"
    Copy-Tree $src $Target -Exclude (Join-Path $src 'manifest')
    if (Test-Path $manifestPath) {
      $manifest = Get-Content $manifestPath -Raw | ConvertFrom-Json
      $cfgHash = $manifest.files.'opencode.json'
      if ($cfgHash -and (Get-FileHash (Join-Path $Target 'opencode.json') -Algorithm SHA256).Hash.ToLowerInvariant() -ne $cfgHash) {
        throw 'Post-restore opencode.json hash mismatch.'
      }
    }
    Write-Host 'Restore complete.'
    exit 0
  }
  'sync' {
    $syncArgs = @((Join-Path $PSScriptRoot 'sync.py'))
    if ($Source) { $syncArgs += @('--source', $Source) }
    $syncArgs += @($Rest | Where-Object { $_ })
    & $py.Source @syncArgs
    exit $LASTEXITCODE
  }
  'doctor' {
    $cfgVersion = 'unknown'; $installerVersion = 'unknown'
    $versionsFile = Join-Path $Root 'config\source\versions.json'
    if (Test-Path $versionsFile) {
      $vj = Get-Content $versionsFile -Raw | ConvertFrom-Json
      $cfgVersion = $vj.configuration
      $installerVersion = $vj.installer
    }
    $ocv = 'not installed'
    if (Get-Command opencode -ErrorAction SilentlyContinue) { $ocv = @(& opencode --version 2>&1)[0] }
    Write-Host "OpenCode application : $ocv"
    Write-Host "Configuration        : $cfgVersion"
    Write-Host "Installer            : v$installerVersion"
    & $py.Source (Join-Path $PSScriptRoot 'doctor.py') '--target' $Target
    exit $LASTEXITCODE
  }
  'init-project' {
    $proj = (Resolve-Path $ProjectPath).Path
    $cfgDir = Join-Path $proj '.opencode'
    $cfgFile = Join-Path $cfgDir 'opencode.jsonc'
    if ((Test-Path $cfgFile) -and -not $Force) {
      throw "Project config already exists: $cfgFile (use -Force to overwrite)."
    }
    New-Item -ItemType Directory -Force -Path $cfgDir | Out-Null
    Copy-Item (Join-Path $Root '.opencode\opencode.jsonc') $cfgFile -Force
    Write-Host "Project initialized: $cfgFile"
    Write-Host 'Start OpenCode in this project; factory-director is the project default agent.'
    exit 0
  }
}
