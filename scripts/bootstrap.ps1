# Portable one-command installer for the OpenCode development environment (Windows-first).
# Usage: install.cmd [-DryRun] [-SkipDependencies] [-NoConfigMerge] [-Replace] [-Live] [-StrictDoctor] [-Target <config-dir>] [-Profile AUTO|CORE|FULL]
param(
  [string]$Target = (Join-Path $env:USERPROFILE '.config\opencode'),
  [switch]$DryRun,
  [switch]$SkipDependencies,
  [switch]$NoConfigMerge,
  [switch]$Replace,
  [switch]$Live,
  [ValidateSet('AUTO', 'CORE', 'FULL')]
  [string]$Profile = 'AUTO',
  [switch]$StrictDoctor
)
$ErrorActionPreference = 'Stop'
# Windows PowerShell 5.1 inherits PSModulePath from the calling shell (e.g. PowerShell 7).
# Incompatible PS7 modules can then shadow core cmdlets (Get-FileHash, ConvertFrom-Json, ...).
# Put this installation's own module path first so the installer works from any caller shell.
$ownModules = Join-Path $PSHOME 'Modules'
$env:PSModulePath = (@($ownModules) + @($env:PSModulePath -split ';' | Where-Object { $_ -and $_ -ne $ownModules })) -join ';'
$Root = Split-Path -Parent $PSScriptRoot

function Step($m) { Write-Host "`n== $m" }
function Info($m) { Write-Host "   $m" }

Step 'OpenCode Software Factory - portable installer'
Info "Repo:   $Root"
Info "Target: $Target"
if ($DryRun) { Info 'Mode:   DRY RUN (no changes)' }

if ([Environment]::OSVersion.Platform -ne 'Win32NT') {
  throw 'Windows-first installer. On Unix run scripts/install.sh and follow README.md.'
}

# Refuse repo-internal or repo-ancestor targets BEFORE writing anything.
$targetFull = [IO.Path]::GetFullPath($Target)
$rootFull = [IO.Path]::GetFullPath($Root)
$sep = [IO.Path]::DirectorySeparatorChar
$cmp = [StringComparison]::OrdinalIgnoreCase
if ($targetFull.Equals($rootFull, $cmp) -or
    $targetFull.StartsWith($rootFull + $sep, $cmp) -or
    $rootFull.StartsWith($targetFull + $sep, $cmp)) {
  throw "Refusing target inside or above the repository: $Target"
}

# Live-profile write protection: the real user profile is never written unless
# -Live is passed explicitly. DryRun stays allowed (it performs no writes) and is
# verified by tests to leave the tree byte-identical. Temporary targets are the default.
$liveProfile = Join-Path $env:USERPROFILE '.config\opencode'
$targetIsLive = $targetFull.TrimEnd($sep).Equals(
  [IO.Path]::GetFullPath($liveProfile).TrimEnd($sep), $cmp)
if ($targetIsLive -and -not $DryRun -and -not $Live) {
  throw "Refusing to write the live profile without -Live: $Target (use -DryRun to preview, or a temporary -Target for tests)."
}
Info ("Target class: " + $(if ($targetIsLive) { 'LIVE PROFILE' } else { 'temporary/alternate' }))

function Find-Cmd($n) { Get-Command $n -ErrorAction SilentlyContinue }

Step 'Checking dependencies'
$wanted = [ordered]@{
  git    = 'Git.Git'
  python = 'Python.Python.3.12'
  node   = 'OpenJS.NodeJS.LTS'
}
$missing = @($wanted.Keys | Where-Object { -not (Find-Cmd $_) })
if ($missing.Count -gt 0) {
  if ($SkipDependencies) {
    throw "Missing required dependencies: $($missing -join ', '). Install them, or rerun without -SkipDependencies."
  }
  if (-not (Find-Cmd 'winget')) {
    throw "Missing dependencies: $($missing -join ', ') (winget unavailable - install them manually)."
  }
  foreach ($m in $missing) {
    Info "Installing $m via winget ($($wanted[$m]))"
    if (-not $DryRun) {
      & winget install --id $wanted[$m] -e --accept-source-agreements --accept-package-agreements
      if ($LASTEXITCODE -ne 0) { throw "winget install failed for $m (exit $LASTEXITCODE)" }
    }
  }
  foreach ($m in $missing) {
    if (-not $DryRun -and -not (Find-Cmd $m)) {
      throw "$m is still not on PATH. Open a new terminal and rerun install.cmd."
    }
  }
}
Info ("Dependencies present: " + (($wanted.Keys | Where-Object { Find-Cmd $_ }) -join ', '))

# Profile selection: FULL (CORE + the pinned third-party skills) is the recommended default
# when its dependency is available (git, needed for the pinned fetch); CORE is the safe minimum.
# -Profile CORE|FULL forces a choice and makes a FULL fetch failure fatal instead of a fallback.
$profileExplicit = $PSBoundParameters.ContainsKey('Profile')
if ($Profile -eq 'AUTO') {
  if (Find-Cmd 'git') {
    $Profile = 'FULL'
    Info 'Profile: AUTO -> FULL (recommended; git available for the pinned skills)'
  } else {
    $Profile = 'CORE'
    Info 'Profile: AUTO -> CORE (git unavailable, pinned skills cannot be fetched)'
  }
} else {
  Info "Profile: $Profile (explicit)"
}

# Conditional/optional capabilities: never installed automatically, but reported so a
# missing one is a named limitation instead of a silent MCP failure.
$conditional = [ordered]@{
  uvx       = 'MarkItDown MCP (uvx markitdown-mcp)'
  npx       = 'Playwright MCP (npx @playwright/mcp)'
  codegraph = 'CodeGraph MCP (codegraph serve --mcp)'
}
foreach ($c in $conditional.Keys) {
  if (-not (Find-Cmd $c)) { Info "CONDITIONAL missing: $c - $($conditional[$c]) will be unavailable." }
}
$chromeCandidates = @(
  (Join-Path $env:ProgramFiles 'Google\Chrome\Application\chrome.exe'),
  (Join-Path ${env:ProgramFiles(x86)} 'Google\Chrome\Application\chrome.exe'),
  (Join-Path $env:LOCALAPPDATA 'Google\Chrome\Application\chrome.exe'),
  (Join-Path ${env:ProgramFiles(x86)} 'Microsoft\Edge\Application\msedge.exe'),
  (Join-Path $env:ProgramFiles 'Microsoft\Edge\Application\msedge.exe')
) | Where-Object { $_ -and (Test-Path $_) }
if (Find-Cmd 'chrome') { $chromeCandidates = @('chrome on PATH') + $chromeCandidates }
if ($chromeCandidates.Count -eq 0) {
  Info 'CONDITIONAL missing: Chrome/Edge - Playwright MCP (--browser chrome) may fail until a Chromium browser is installed.'
} else {
  Info ("Browser runtime: " + (@($chromeCandidates) | Select-Object -First 1))
}

# Disk space: check the nearest existing ancestor of the target (250 MB minimum).
$probe = $targetFull
while (-not (Test-Path $probe)) {
  $parent = Split-Path -Parent $probe
  if (-not $parent -or $parent -eq $probe) { break }
  $probe = $parent
}
try {
  $drive = (Get-Item $probe).PSDrive
  if ($drive -and $null -ne $drive.Free) {
    $freeMb = [math]::Round($drive.Free / 1MB)
    if ($drive.Free -lt 250MB) { throw "Insufficient disk space on $($drive.Name): $freeMb MB free, 250 MB required." }
    Info "Disk space: $freeMb MB free on $($drive.Name):"
  }
} catch [System.Management.Automation.RuntimeException] { throw } catch { Info "Disk space: could not be determined for $probe (continuing)." }

Step 'Checking OpenCode'
$oc = Find-Cmd 'opencode'
if (-not $oc) {
  if ($SkipDependencies) { throw 'OpenCode CLI missing. Install with: npm install -g @opencode/cli' }
  if (-not (Find-Cmd 'npm')) { throw 'OpenCode missing and npm unavailable. Install Node.js first.' }
  Info 'Installing OpenCode CLI: npm install -g @opencode/cli'
  if (-not $DryRun) {
    & npm install -g '@opencode/cli'
    if ($LASTEXITCODE -ne 0) { throw 'npm install of @opencode/cli failed' }
    $oc = Find-Cmd 'opencode'
  }
}
$cfgVersion = 'unknown'
$installerVersion = 'unknown'
$versionsFile = Join-Path $Root 'config\source\versions.json'
if (Test-Path $versionsFile) {
  $vj = Get-Content $versionsFile -Raw | ConvertFrom-Json
  $cfgVersion = $vj.configuration
  $installerVersion = $vj.installer
}
if ($oc) {
  $ver = @(& opencode --version 2>&1)[0]
  Info "OpenCode application : $ver"
  if ("$ver" -match '(\d+)\.\d+\.\d+' -and [int]$Matches[1] -lt 2) {
    throw "OpenCode v1 is unsupported; upgrade to v2.x (npm install -g @opencode/cli)."
  }
} else {
  Info 'OpenCode application : not installed'
}
Info "Configuration        : $cfgVersion"
Info "Installer            : v$installerVersion"

$py = (Find-Cmd 'python')
if (-not $py) { $py = (Find-Cmd 'py') }
if (-not $py) { throw 'Python is required to run the factory scripts.' }

Step 'Backing up existing configuration'
$configBackup = $null
$replaceBackup = $null
$archivedPerf = $null
if ($Replace -and (Test-Path $Target)) {
  $rstamp = Get-Date -Format 'yyyyMMdd-HHmmss'
  $rbk = Join-Path $Target ".factory-backup\pre-replace-$rstamp"
  if (-not $DryRun) {
    New-Item -ItemType Directory -Force -Path $rbk | Out-Null
    # Never copy the backup tree into itself (robocopy would recurse until path limits).
    & robocopy $Target $rbk /E /XJ /XD (Join-Path $Target '.factory-backup') /NFL /NDL /NJH /NJS /NP | Out-Null
    if ($LASTEXITCODE -gt 7) { throw "Replace backup failed (robocopy exit $LASTEXITCODE)" }
    foreach ($cfgName in 'opencode.json', 'opencode.jsonc') {
      $cfgFile = Join-Path $Target $cfgName
      if (Test-Path $cfgFile) { Remove-Item $cfgFile }
    }
    $replaceBackup = $rbk
    Info "Replace mode: configuration backed up to $rbk and reset to the repository template."
  } else {
    Info 'Replace mode (dry-run): configuration would be backed up and reset to the repository template.'
  }
}
$hasJson = Test-Path (Join-Path $Target 'opencode.json')
$hasJsonc = Test-Path (Join-Path $Target 'opencode.jsonc')
$configExistedBefore = $hasJson -or $hasJsonc
if (-not $hasJson -and -not $hasJsonc) {
  $tplSeed = Join-Path $Root 'config\generated\opencode.template.json'
  if (Test-Path $tplSeed) {
    if (-not $DryRun) {
      New-Item -ItemType Directory -Force -Path $Target | Out-Null
      Copy-Item $tplSeed (Join-Path $Target 'opencode.json')
    }
    Info 'No existing config: seeded opencode.json from config/generated/opencode.template.json'
  }
}
if (Test-Path (Join-Path $Target 'opencode.json')) {
  $stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
  $bk = Join-Path $Target ".factory-backup\pre-bootstrap-$stamp"
  if (-not $DryRun) {
    New-Item -ItemType Directory -Force -Path $bk | Out-Null
    Copy-Item (Join-Path $Target 'opencode.json') $bk
    $configBackup = Join-Path $bk 'opencode.json'
    Info "Existing opencode.json preserved; copy: $bk"
  } else {
    Info "Existing opencode.json would be preserved (dry-run, nothing copied)."
  }
} else {
  Info 'No existing opencode.json at target.'
}

# Name collision: a V18 performance-engineer.md must be archived, never overwritten.
# The live agents file may instead be a *prior V19 revision* (different from the current
# repo version). The true V18 archive can already exist with different content, so both
# distinct contents are preserved:
#   retired/performance-engineer.v18.md                  (existing archive - never touched)
#   retired/performance-engineer.pre-v20.<sha256>.md     (deterministic second archive)
$perfExisting = Join-Path $Target 'agents\performance-engineer.md'
$preservedPerf = $null
if (Test-Path $perfExisting) {
  $perfHash = (Get-FileHash $perfExisting -Algorithm SHA256).Hash
  $perfRepo = (Get-FileHash (Join-Path $Root '.opencode\agents\performance-engineer.md') -Algorithm SHA256).Hash
  if ($perfHash -ne $perfRepo) {
    $retiredDir = Join-Path $Target 'retired'
    $archive = Join-Path $retiredDir 'performance-engineer.v18.md'
    if (-not (Test-Path $archive)) {
      # First legacy collision: move the V18 file into the archive (existing behavior).
      if (-not $DryRun) {
        New-Item -ItemType Directory -Force -Path $retiredDir | Out-Null
        Copy-Item $perfExisting $archive
        if ((Get-FileHash $archive -Algorithm SHA256).Hash -ne $perfHash) { throw 'archive hash verification failed.' }
        Remove-Item $perfExisting
        $archivedPerf = $archive
        Info "Archived V18 performance-engineer.md -> retired\performance-engineer.v18.md"
      } else {
        Info 'Would archive existing V18 performance-engineer.md before install.'
      }
    } else {
      # The V18 archive already exists: never overwrite it. Preserve the live content
      # under a deterministic hash-named copy and leave the live file in place so
      # install.py's own backup lets an explicit rollback restore it exactly.
      $existingHash = (Get-FileHash $archive -Algorithm SHA256).Hash
      if ($existingHash -eq $perfHash) {
        Info 'performance-engineer.md already preserved at retired\performance-engineer.v18.md (identical hash).'
      } else {
        $secondary = Join-Path $retiredDir ("performance-engineer.pre-v20." + $perfHash.ToLowerInvariant() + ".md")
        if ((Test-Path $secondary) -and ((Get-FileHash $secondary -Algorithm SHA256).Hash -ne $perfHash)) {
          throw "archive collision: $secondary exists with different content (expected $perfHash)."
        }
        if (-not $DryRun) {
          New-Item -ItemType Directory -Force -Path $retiredDir | Out-Null
          if (-not (Test-Path $secondary)) { Copy-Item $perfExisting $secondary }
          if ((Get-FileHash $secondary -Algorithm SHA256).Hash -ne $perfHash) { throw 'secondary archive hash verification failed.' }
          $preservedPerf = $secondary
          Info "Preserved prior performance-engineer.md -> retired\$((Split-Path -Leaf $secondary)) (existing V18 archive untouched)"
        } else {
          Info 'Would preserve existing performance-engineer.md under a hash-named archive.'
        }
      }
    }
  }
}

Step 'Installing agents, skills and plugins'
$installArgs = @((Join-Path $PSScriptRoot 'install.py'), '--target', $Target)
if ($DryRun) { $installArgs += '--dry-run' }
$installStamp = $null
try {
  $installOutput = & $py.Source @installArgs 2>&1
  $installOutput | ForEach-Object { Write-Host $_ }
  if ($LASTEXITCODE -ne 0) { throw "install.py failed (exit $LASTEXITCODE)" }
  $manifestLine = @($installOutput | Where-Object { "$_" -match 'backup manifest:\s*(.+)$' })
  if ($manifestLine.Count -ge 1) {
    $manifestText = "$($manifestLine[-1])"
    if ($manifestText -match 'backup manifest:\s*(.+)$') {
      # install.py prints ...\.factory-backup\<stamp>\manifest.json; keep <stamp>.
      $installStamp = Split-Path -Leaf (Split-Path -Parent $Matches[1].Trim())
    }
  }

  if (-not $NoConfigMerge -and -not $DryRun) {
    Step 'Merging configuration template'
    $tpl = Join-Path $Root 'config\generated\opencode.template.json'
    $jsonPath = Join-Path $Target 'opencode.json'
    $jsoncPath = Join-Path $Target 'opencode.jsonc'
    if (-not (Test-Path $jsonPath) -and (Test-Path $jsoncPath)) {
      if (Test-Path $tpl) {
        $jStamp = Get-Date -Format 'yyyyMMdd-HHmmss'
        $jcBackup = Join-Path $Target ".factory-backup\pre-jsonc-merge-$jStamp"
        New-Item -ItemType Directory -Force -Path $jcBackup | Out-Null
        Copy-Item $jsoncPath $jcBackup
        $jsoncMerged = $true
        $jsoncPreCopy = Join-Path $jcBackup 'opencode.jsonc'
        Info "JSONC-only profile: opencode.jsonc backed up to $jcBackup"
        Info 'Merging into opencode.jsonc (line comments are not preserved; backup kept)'
        & $py.Source (Join-Path $PSScriptRoot 'merge-template.py') --target $Target --template $tpl --jsonc
        if ($LASTEXITCODE -ne 0) { throw "merge-template.py --jsonc failed (exit $LASTEXITCODE)" }
      } else {
        Info 'No config template found; skipped.'
      }
    } elseif (Test-Path $jsonPath) {
      if (Test-Path $tpl) {
        & $py.Source (Join-Path $PSScriptRoot 'merge-template.py') --target $Target --template $tpl
        if ($LASTEXITCODE -ne 0) { throw "merge-template.py failed (exit $LASTEXITCODE)" }
      } else {
        Info 'No config template found; skipped.'
      }
    } else {
      Info 'No config file at target; skipped.'
    }

    # Transaction record: lets rollback.py restore the merged opencode.json only
    # when it is unchanged since this install (post hash), never after user edits.
    Step 'Recording configuration transaction'
    $cfgPath = Join-Path $Target 'opencode.json'
    if ($installStamp -and (Test-Path $cfgPath)) {
      $txDir = Join-Path $Target ".factory-backup\$installStamp"
      if (Test-Path $txDir) {
        $preCfg = $null
        if ($replaceBackup -and (Test-Path (Join-Path $replaceBackup 'opencode.json'))) {
          $preCfg = Join-Path $replaceBackup 'opencode.json'
        } elseif ($configExistedBefore -and $configBackup -and (Test-Path $configBackup)) {
          # $configBackup may be the just-seeded template on a fresh target; only count it
          # as the pre-install state when a config actually existed before seeding.
          $preCfg = $configBackup
        }
        $restoreRel = 'config-restore/opencode.json'
        $restoreFile = Join-Path $txDir $restoreRel
        $preAbsent = $false
        $preHash = $null
        if ($preCfg) {
          New-Item -ItemType Directory -Force -Path (Split-Path -Parent $restoreFile) | Out-Null
          Copy-Item $preCfg $restoreFile -Force
          $preHash = (Get-FileHash $restoreFile -Algorithm SHA256).Hash.ToLowerInvariant()
        } else {
          $preAbsent = $true
        }
        $postHash = (Get-FileHash $cfgPath -Algorithm SHA256).Hash.ToLowerInvariant()
        $tx = [ordered]@{
          schema       = 1
          created      = $installStamp
          config       = 'opencode.json'
          pre_absent   = $preAbsent
          pre_hash     = $preHash
          post_hash    = $postHash
          restore_file = $(if ($preAbsent) { $null } else { $restoreRel })
        }
        [IO.File]::WriteAllText((Join-Path $txDir 'transaction.json'), ($tx | ConvertTo-Json),
          (New-Object System.Text.UTF8Encoding($false)))
        Info "Transaction recorded (config pre/post hashes): .factory-backup\$installStamp\transaction.json"
      }
    }
    if ($installStamp -and $jsoncMerged -and (Test-Path $jsoncPath)) {
      $txDir = Join-Path $Target ".factory-backup\$installStamp"
      if (Test-Path $txDir) {
        $restoreRel = 'config-restore/opencode.jsonc'
        $restoreFile = Join-Path $txDir $restoreRel
        New-Item -ItemType Directory -Force -Path (Split-Path -Parent $restoreFile) | Out-Null
        Copy-Item $jsoncPreCopy $restoreFile -Force
        $preHash = (Get-FileHash $restoreFile -Algorithm SHA256).Hash.ToLowerInvariant()
        $postHash = (Get-FileHash $jsoncPath -Algorithm SHA256).Hash.ToLowerInvariant()
        $tx = [ordered]@{
          schema       = 1
          created      = $installStamp
          config       = 'opencode.jsonc'
          pre_absent   = $false
          pre_hash     = $preHash
          post_hash    = $postHash
          restore_file = $restoreRel
        }
        [IO.File]::WriteAllText((Join-Path $txDir 'transaction.json'), ($tx | ConvertTo-Json),
          (New-Object System.Text.UTF8Encoding($false)))
        Info "Transaction recorded (JSONC pre/post hashes): .factory-backup\$installStamp\transaction.json"
      }
    }
  }

  if ($Profile -eq 'FULL' -and -not $DryRun) {
    Step 'Installing pinned skills (FULL profile)'
    $skillManifests = @('skills.motion.json', 'skills.frontend-design.json',
      'skills.interface-design.json', 'skills.jakub-ui.json') |
      ForEach-Object { Join-Path $Root "config\source\$_" }
    $motionIds = @()
    $motionBefore = @()
    $fetchFailed = $null
    foreach ($skillManifest in $skillManifests) {
      if (-not (Test-Path $skillManifest)) {
        $fetchFailed = "missing manifest: $skillManifest"
        break
      }
      $manifestIds = @((Get-Content $skillManifest -Raw | ConvertFrom-Json).skills.id)
      $motionIds += $manifestIds
      $motionBefore += @($manifestIds | Where-Object { Test-Path (Join-Path $Target "skills\$_") })
      & $py.Source (Join-Path $PSScriptRoot 'fetch-skills.py') --target (Join-Path $Target 'skills') --manifest $skillManifest
      if ($LASTEXITCODE -ne 0) {
        $fetchFailed = "fetch-skills.py failed (exit $LASTEXITCODE) for $(Split-Path -Leaf $skillManifest)"
        break
      }
    }
    if ($fetchFailed) {
      if ($profileExplicit) { throw $fetchFailed }
      # AUTO-selected FULL: an offline or rate-limited fetch must not fail the whole install.
      Info "FULL pinned skills unavailable ($fetchFailed) - continuing with the CORE skill set."
      foreach ($m in $motionIds) {
        if ($motionBefore -notcontains $m) {
          $md = Join-Path $Target "skills\$m"
          if (Test-Path $md) { Remove-Item $md -Recurse -Force }
        }
      }
      $motionBefore = $null
      $Profile = 'CORE'
    }
  }

  if ($StrictDoctor) {
    Step 'Doctor (strict: a failure triggers rollback)'
    & $py.Source (Join-Path $PSScriptRoot 'doctor.py') --target $Target --install-profile $Profile
    if ($LASTEXITCODE -ne 0) { throw "doctor failed (exit $LASTEXITCODE) with -StrictDoctor" }
  }
} catch {
  $failure = $_
  Info 'INSTALLATION FAILED - restoring the pre-install state'
  if ($installStamp -and -not $DryRun) {
    Info ("installer backup stamp: [" + $installStamp + "]")
    & $py.Source (Join-Path $PSScriptRoot 'rollback.py') --target $Target --backup $installStamp
    Info "rollback.py exit: $LASTEXITCODE"
  }
  if ($configBackup -and (Test-Path $configBackup) -and -not $DryRun) {
    Copy-Item $configBackup (Join-Path $Target 'opencode.json') -Force
    Info 'opencode.json restored from its pre-install copy'
  }
  if ($replaceBackup -and (Test-Path (Join-Path $replaceBackup 'opencode.json')) -and -not $DryRun) {
    Copy-Item (Join-Path $replaceBackup 'opencode.json') (Join-Path $Target 'opencode.json') -Force
    Info 'opencode.json restored from the pre-replace backup'
  }
  if ($archivedPerf -and (Test-Path $archivedPerf) -and -not $DryRun) {
    Copy-Item $archivedPerf (Join-Path $Target 'agents\performance-engineer.md') -Force
    Remove-Item $archivedPerf
    Info 'Archived V18 performance-engineer.md restored'
  }
  if ($null -ne $motionBefore -and -not $DryRun) {
    foreach ($m in $motionIds) {
      if ($motionBefore -notcontains $m) {
        $md = Join-Path $Target "skills\$m"
        if (Test-Path $md) { Remove-Item $md -Recurse -Force; Info "Removed FULL-profile skill after failure: $m" }
      }
    }
  }
  throw $failure
}

if (-not $DryRun) {
  Step 'Doctor (read-only target diagnosis)'
  & $py.Source (Join-Path $PSScriptRoot 'doctor.py') --target $Target --install-profile $Profile
  Info "doctor exit: $LASTEXITCODE"
}

# Provenance for a preserved prior performance-engineer.md (idempotent by content hash).
if ($preservedPerf -and -not $DryRun) {
  $prov = Join-Path (Split-Path -Parent $preservedPerf) 'ARCHIVE_PROVENANCE.md'
  $entryHash = $perfHash.ToLowerInvariant()
  if (-not (Test-Path $prov) -or -not (Select-String -Path $prov -SimpleMatch $entryHash -Quiet)) {
    $v18 = Join-Path (Split-Path -Parent $preservedPerf) 'performance-engineer.v18.md'
    $note = if ((Test-Path $v18) -and ((Get-FileHash $v18 -Algorithm SHA256).Hash -ne $perfHash)) {
      'existing performance-engineer.v18.md preserved with different content'
    } else {
      'no conflicting prior archive'
    }
    Add-Content -Path $prov -Value ("- {0} | source: agents/performance-engineer.md | sha256: {1} | archived: {2} | {3}" -f (Get-Date -Format o), $entryHash, (Split-Path -Leaf $preservedPerf), $note)
    Info 'Archive provenance recorded: retired\ARCHIVE_PROVENANCE.md'
  }
}

Step 'Summary'
Info "Environment installed into: $Target"
Info 'Manual authentication still required (nothing secret is stored in the repo):'
Info '  Model providers : run  opencode auth login'
Info '  MCP servers     : set the env vars from env.example, or edit your global config'
Info '  Details         : docs/integrations/mcp-auth.md'
Info 'Next: start a new OpenCode session and run  opencode debug agents'
exit 0
