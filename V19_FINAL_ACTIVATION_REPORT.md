# V19 final activation report

**Decision: BLOCKED for global installation.** The existing project-scoped factory is usable for trusted development; the disposable PM benchmark and file-level activation/rollback worked. A supported, independently observable merged-runtime permission check is still missing. This is a material safety gap when installing a broad default agent for every project, not a requirement to reconstruct historical model bytes or run all 25 tests.

## What was verified

| Area | Evidence and scope |
|---|---|
| Source and freeze | Frozen RC2 source `4b84f61420a2d8bc7c00e9cf100f5e38e3fe63ea`. Archive matches the manifest: 98 entries in order, 272743 bytes, SHA-256 `fa58109f9074f22236ce30178b5c9f7234d0757e50c04fc4a46a70e6fe18ff0e`. Local activation fixes are separate; the frozen archive does **not** contain them. |
| Live baseline | OpenCode v2.6.3; model-safe path commands resolved the config to `%USERPROFILE%\.config\opencode` and state to `%USERPROFILE%\.local\state\opencode`. Four previously audited config files still matched their earlier hashes. Current config has 15 legacy agent files, 52 skill directories, nine MCP registrations and one pre-existing plugin registration. The live global agent default is still legacy. |
| Private backup | A private byte copy at `%USERPROFILE%\V19-activation-backup\751fe1089dd7452ab6051a18690b84cd\config-bytecopy` and the adjacent `hashes\manifest.json` were created. Live and copy inventories of 336 files and 83 directories matched; all 336 SHA-256 values matched the manifest and copy. User-only Windows access rules were checked on the private copies. Keep it outside source control, outside guest/test environments and out of shared storage. Data/state (including model and OAuth databases) were not copied. |
| Model/provider | No explicit default model or provider override in the inspected global/project config files or scanned agent/command frontmatter. No matching config/model override env key in the observed shell. OpenCode's current docs describe global → project/closer project → system/managed precedence, with session/agent/command selection in addition to configured default; docs were not indexed for v2.6.3. Installed `debug --help` lists config-source discovery, not a safe effective-model probe; no live `debug config` dump, session export or new session was used. **Effective selection UNKNOWN; preserve it.** Current `model.json`: 365 bytes, mtime `2026-12-18T04:27:39.3773739Z`, SHA-256 `9e453ff55cf0b13cb64a2103bcc155f81cf2e55b009791574d9a3d6ece96c429`, unchanged during this work. Earlier byte change is confirmed; effective selection change and writer remain unknown and do not alone block activation. |
| Representative development | Reused the existing disposable PM app rather than rebuilding a duplicate. `python tests/post_release_pm_test.py` exit 0, **92/92** (real loopback service and disposable store); `python tests/contrast_check_studio.py` **50 PASS, 0 FAIL**. [Prior benchmark](POST_RELEASE_VALIDATION_REPORT.md) records actual architect/design/frontend/backend/QA/reviewer sessions and browser results. QA `ses_d788830dbffeuxEDDyzGQ3J0Ep` rechecked scope. No new full-stack build, browser capture or attributable merged-runtime concurrency claim. |
| Factory regressions | `python scripts/verify.py --skip-live` exit 0, **5/5**, including integration 23/23 and contrast 14/14. Prior 15-agent discovery and skill/plugin evidence remain useful, but do not prove execution of all integrations in the merged profile. |
| Activation and rollback | Synthetic Windows rehearsal: config/state path checks, snapshot, install and merge dry-run/apply, pre-retirement doctor and installer rollback succeeded; all 77 baseline config file hashes and the inventory matched after two targeted restores, excluding the installer audit directory. Scratch cleanup verified. Focused follow-ups passed directory, outside stamp, traversal, junction and hardlink refusal; rollback preserves edited files with an incomplete result, and restores recorded installed bytes. Pinned merge and mismatch refusal passed; a synthetic interrupted-copy ledger preserved partial bytes and reported incomplete. Abrupt power loss was not reproduced. These are file-operation tests, not OS isolation. |

The local install/rollback changes refuse unsafe destinations and external backup stamps, record expected file hashes before writing, and preserve modified or partial files with a nonzero status. The merge can pin planned bytes before applying. The migration guide preserves any snippet the rollback tool kept. None of this claims protection against concurrent changes or power-loss durability. QA moved the rejected prototype to `tests/quarantine/runtime_security_test.py.disabled`; its SHA-256 matched the pre-move digest, and it is outside the root test glob. Prior reports and logs were preserved. The frozen RC2 checkpoint `4b84f61` is unchanged; this activation hardening is a separate, unpushed local checkpoint committed together with this report. No production roster, model settings, or MCP registrations were changed.

## Remaining limitations and exact next action

- **BLOCKING — merged permission enforcement.** The 12D prototype could count model prose and generic events as denials; it also used automatic approval and an unapproved indirect CLI route. Do not run or package it. This host reported Windows 11 Pro, Sandbox feature `Containers-DisposableClientVM` **Disabled** (CIM InstallState `2`, documented by [Microsoft](https://learn.microsoft.com/en-us/windows/win32/cimwin32prov/win32-optionalfeature)), no Sandbox executable and no present hypervisor. The elevated feature query was not used successfully; no virtualization changes were made. WSL command presence did not establish an approved isolated guest; no guest or independent execution route was verified. `HOME` redirection is not host-profile protection. Supply an already-approved disposable guest with no host profile mount, shares, clipboard or credential forwarding; prove guest-local writes and lack of access to host-only harmless sentinels. Then run **one real allowed specialist edit and one forbidden cross-owner edit** and capture trusted actor, attempted target, actual permission decision and before/after sentinel hashes. Reproduce the negative independently. No model prose, `--auto`, role permission changes, or shell-denial workaround. This is a focused check, not another phase.
- **BLOCKING for broad everyday global use — global runtime logging path.** The documented F7 issue remains: the auto-loaded plugin writes project-relative logs without link containment. A project-controlled linked path can redirect those writes. For general global use, make logging refuse linked targets or write to a controlled location, then verify an ordinary event is recorded and a disposable linked sink remains unchanged. Do not rely on prompt instructions to protect this path.
- **NON-BLOCKING in trusted project scope / UNKNOWN:** merged specialist ownership and overlap, optional MCP authentication/connectivity and user-global skill execution were not rerun. Credential *configuration* preservation was checked by hashes/merge comparison, not by authenticating. EM stays installed; no Stage 5 action is needed for a pre-retirement merge. No redo of the full matrix or historical model forensics is needed for the narrower decision.

## Windows procedure — prepared, **do not execute globally now**

Use PowerShell 7 from the reviewed local source. Close OpenCode and other config writers first. Confirm the target with `opencode debug paths config`; if it is not the expected directory, stop. Keep both the backup and the exact installer stamp. Do not use the frozen tarball for the local rollback hardening.

**Backup:** a verified private full copy already exists. Refresh it into a **new** child of the same audited, ACL-restricted, non-synced backup parent just before an authorized change, or stop if that parent is absent/untrusted. Never put the private copy into a disposable test guest. In the following commands, `Run-Py` stops on any nonzero result; the baseline snapshot must match the private copy and source, with no additional files (the supported manifest excludes `.factory-backup/**`).

```powershell
$ErrorActionPreference = 'Stop'
function Run-Py { python @args; if ($LASTEXITCODE -ne 0) { throw "Python step failed: $LASTEXITCODE" } }
$target = Join-Path $env:USERPROFILE '.config\opencode'
$private = Join-Path $env:USERPROFILE 'V19-activation-backup'
function Assert-NoLinks($path) {
  $item = Get-Item -LiteralPath $path -Force
  while ($item) {
    if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or $item.LinkType) { throw 'Linked path refused' }
    $item = if ($item.PSIsContainer) { $item.Parent } else { $item.Directory }
  }
}
$sid = [System.Security.Principal.WindowsIdentity]::GetCurrent().User.Value
function Assert-Private($path, [switch]$Inherited) {
  $acl = Get-Acl -LiteralPath $path
  $rules = @($acl.GetAccessRules($true,$true,[System.Security.Principal.SecurityIdentifier]))
  if ($rules.Count -ne 1 -or $rules[0].IdentityReference.Value -ne $sid -or
      $rules[0].AccessControlType -ne 'Allow' -or ($Inherited -and !$rules[0].IsInherited)) {
    throw 'Private backup ACL not verified'
  }
}
Assert-NoLinks $private
Assert-NoLinks $target
if ((opencode debug paths config) -ne $target -or $LASTEXITCODE -ne 0) { throw 'Unexpected OpenCode config path' }
if (!(Get-Acl -LiteralPath $private).AreAccessRulesProtected) { throw 'Backup parent inherits access rules' }
Assert-Private $private # also verify manually this directory is not synced or shared
if (Get-ChildItem -LiteralPath $target -Force -Recurse -Attributes ReparsePoint) { throw 'Linked source refused' }
$snapshot = Join-Path $private ([guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $snapshot | Out-Null
Assert-Private $snapshot
$aclProbeDir = Join-Path $snapshot 'acl-probe'
New-Item -ItemType Directory -Path $aclProbeDir | Out-Null
$aclProbeFile = Join-Path $aclProbeDir 'probe.txt'
Set-Content -LiteralPath $aclProbeFile -Value 'ACL inheritance check; no user data'
Assert-Private $aclProbeDir -Inherited
Assert-Private $aclProbeFile -Inherited
$hashDir = Join-Path $snapshot 'hashes'
$copy = Join-Path $snapshot 'config-bytecopy'
Run-Py scripts/backup-config.py --source $target --dest $hashDir
Copy-Item -LiteralPath $target -Destination $copy -Recurse -Force
Assert-Private $copy
Get-ChildItem -LiteralPath $snapshot -Force -Recurse | ForEach-Object { Assert-Private $_.FullName }
Run-Py scripts/backup-config.py --source $copy --dest (Join-Path $snapshot 'copy-hashes')
$baseline = (Get-Content (Join-Path $hashDir 'manifest.json') -Raw | ConvertFrom-Json -AsHashtable).files
function Assert-Manifest($directory) {
  $m = (Get-Content (Join-Path $directory 'manifest.json') -Raw | ConvertFrom-Json -AsHashtable).files
  if ($m.Count -ne $baseline.Count) { throw 'File inventory differs' }
  foreach ($key in $baseline.Keys) { if ($m[$key] -ne $baseline[$key]) { throw 'File hash differs' } }
}
Assert-Manifest (Join-Path $snapshot 'copy-hashes')
Run-Py scripts/backup-config.py --source $target --dest (Join-Path $snapshot 'source-recheck')
Assert-Manifest (Join-Path $snapshot 'source-recheck')
```

**Install and merge:** authorized only after the blockers above are addressed. Refuse if source paths or target components are reparse points, any unexpected file would be overwritten, or the fresh source no longer matches the audited V18 baseline. Verify the backup inventory, ACL and digest before any move. Run the first dry-run to review the plan; the only intended legacy collision is performance-engineer.

```powershell
Run-Py scripts/install.py --target $target --dry-run
$perf = Join-Path $target 'agents\performance-engineer.md'
$retired = Join-Path $target 'retired'
$archive = Join-Path $retired 'performance-engineer.v18.md'
if (Test-Path -LiteralPath $archive) { throw 'Existing archive: stop and reconcile' }
Assert-NoLinks $perf
if ((Get-FileHash -LiteralPath $perf).Hash -ne $baseline['agents/performance-engineer.md']) { throw 'Legacy file changed' }
if (Test-Path -LiteralPath $retired) { Assert-NoLinks $retired }
New-Item -ItemType Directory -Path $retired -Force | Out-Null
Move-Item -LiteralPath $perf -Destination $archive
if ((Get-FileHash -LiteralPath $archive).Hash -ne $baseline['agents/performance-engineer.md']) { throw 'Archive hash mismatch' }
Run-Py scripts/install.py --target $target --dry-run   # stop on any unapproved overwrite
python scripts/install.py --target $target | Tee-Object -FilePath (Join-Path $snapshot 'install-journal.txt')
if ($LASTEXITCODE -ne 0) { throw 'Install interrupted; use the backup stamp in the private journal' }
$paths = @(Get-Content -LiteralPath (Join-Path $snapshot 'install-journal.txt') |
  Where-Object { $_ -match '^backup manifest: .+[\\/]manifest\.json$' })
if ($paths.Count -ne 1) { throw 'Installer stamp not recorded; do not merge' }
$stamp = Split-Path (Split-Path ($paths[0] -replace '^backup manifest: ','') -Parent) -Leaf
Set-Content -LiteralPath (Join-Path $snapshot 'installer-stamp.txt') -Value $stamp
$plan = @(Run-Py scripts/merge-config.py --target $target --dry-run)
$plan
# Must propose only default_agent and the audited permission union; MCP canonical hash unchanged.
$hashLine = @($plan | Where-Object { $_ -match '^planned-config-sha256=[a-f0-9]{64}$' })
if ($hashLine.Count -ne 1) { throw 'No unique planned merge digest' }
$mergedHash = $hashLine[0].Split('=')[1]
Set-Content -LiteralPath (Join-Path $snapshot 'planned-merge-hash.txt') -Value $mergedHash
Run-Py scripts/merge-config.py --target $target --apply --expect-sha256 $mergedHash
Run-Py scripts/doctor.py --target $target --profile merge --phase pre-retirement --baseline (Join-Path $hashDir 'manifest.json')
Run-Py scripts/verify.py --skip-live
```

Verify discovery from the existing approved neutral Temp directory (not the factory repository), then inspect the selected agent/model in the normal client without changing it. Do not dump the live merged config. The merge helper is the supported configuration merge step; do not paste or replace the snippet wholesale. Do not retire EM.

```powershell
$expectedIds = @(Get-ChildItem -LiteralPath '.opencode\agents' -File -Filter '*.md' | ForEach-Object BaseName)
if ($expectedIds.Count -ne 15) { throw 'Unexpected source roster' }
Push-Location (Join-Path $env:LOCALAPPDATA 'Temp\opencode')
try {
  $discovery = @(opencode --standalone debug agents)
  if ($LASTEXITCODE -ne 0) { throw 'Discovery failed' }
  $ids = @((($discovery -join "`n") | ConvertFrom-Json) | ForEach-Object id)
  if (@($expectedIds | Where-Object { $_ -notin $ids }).Count -ne 0) { throw 'Missing V19 agent' }
  if ('engineering-manager' -notin $ids) { throw 'V18 manager unexpectedly absent' }
} finally { Pop-Location }
```

**Rollback:** close writers. In a new shell, reselect the exact private snapshot and recreate the variables/functions from the backup block without rerunning backup. If the install did not record a ledger, stop and inspect the private journal and audit directory; do not guess a stamp. If no installer write began, reverse only the verified archive move. This sequence restores only migration-owned paths. If any tool reports incomplete rollback, retain the current files, archive, and backup for manual reconciliation.

```powershell
$stampFile = Join-Path $snapshot 'installer-stamp.txt'
$stamp = if (Test-Path -LiteralPath $stampFile) { (Get-Content -LiteralPath $stampFile -Raw).Trim() }
else {
  $entries = @(Get-Content -LiteralPath (Join-Path $snapshot 'install-journal.txt') |
    Where-Object { $_ -match '^backup manifest: .+[\\/]manifest\.json$' })
  if ($entries.Count -ne 1) { throw 'Unique installer stamp not recorded; stop' }
  Split-Path (Split-Path ($entries[0] -replace '^backup manifest: ','') -Parent) -Leaf
}
$planFile = Join-Path $snapshot 'planned-merge-hash.txt'
$mergedHash = if (Test-Path -LiteralPath $planFile) { (Get-Content -LiteralPath $planFile -Raw).Trim() }
$perf = Join-Path $target 'agents\performance-engineer.md'
$archive = Join-Path $target 'retired\performance-engineer.v18.md'
$config = Join-Path $target 'opencode.json'
$saved = Join-Path $copy 'opencode.json'
Assert-NoLinks $config
Assert-NoLinks $saved
Assert-NoLinks $archive
$now = (Get-FileHash -LiteralPath $config).Hash
if ((Get-FileHash -LiteralPath $saved).Hash -ne $baseline['opencode.json']) { throw 'Unverified restore source' }
if ($now -ne $baseline['opencode.json'] -and (!$mergedHash -or $now -ne $mergedHash)) { throw 'Config changed outside migration' }
if ((Get-FileHash -LiteralPath $archive).Hash -ne $baseline['agents/performance-engineer.md']) { throw 'Archive differs from backup' }
if (Test-Path -LiteralPath $perf) {
  Assert-NoLinks $perf
  if ((Get-FileHash -LiteralPath $perf).Hash -ne (Get-FileHash -LiteralPath '.opencode/agents/performance-engineer.md').Hash) {
    throw 'Active performance file changed outside migration'
  }
}
Run-Py scripts/rollback.py --target $target --backup $stamp --dry-run
Run-Py scripts/rollback.py --target $target --backup $stamp
if ($now -ne $baseline['opencode.json']) {
  Copy-Item -LiteralPath $saved -Destination $config -Force
}
if ((Test-Path -LiteralPath $perf) -or (Get-FileHash -LiteralPath $archive).Hash -ne $baseline['agents/performance-engineer.md']) {
  throw 'Collision restore needs manual reconciliation'
}
Move-Item -LiteralPath $archive -Destination $perf
$restoreAudit = Join-Path $snapshot ('restore-audit-' + [guid]::NewGuid().ToString('N'))
Run-Py scripts/backup-config.py --source $target --dest $restoreAudit
Assert-Manifest $restoreAudit
```

Compare directory inventory with the private copy and leave any new empty directory for explicit reconciliation; do not delete user edits or backup material to make a check green. This procedure never restores model state or OAuth/session databases.

## Independent review and approvals

Principal Reviewer `ses_d78830627fferFRA4tUv269329`: initial **NO-SHIP** for both scopes. After focused repairs and reinspection: **SHIP for the local hardening checkpoint only; NO-SHIP for global activation**. The reviewer inspected source and procedure, did not execute any tests or read the live profile. The independent merged denial is still unverified. The local-only approval changes neither frozen RC2 nor the global decision. Global installation/default-agent change, EM retirement, OS configuration changes and release actions remain separate user decisions. No global install, push, tag, publication, or retirement occurred.
