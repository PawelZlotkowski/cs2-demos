[CmdletBinding()]
param([switch]$Live)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '../stop-local.ps1')

function Assert-Equal($Actual, $Expected, [string]$Message) {
    if (($Actual | ConvertTo-Json -Depth 10 -Compress) -ne ($Expected | ConvertTo-Json -Depth 10 -Compress)) { throw $Message }
}
function New-TestProcess([int]$Id, [int]$ParentId, [string]$Name, [string]$Command, [int]$Age = 0) {
    [pscustomobject]@{ ProcessId = $Id; ParentProcessId = $ParentId; Name = $Name; CommandLine = $Command; CreationDate = ([datetime]'2026-01-01').AddSeconds($Age) }
}
$testRoot = 'C:\projects\Round Reviewer [test]'
$fixtures = @(
    (New-TestProcess 10 0 'powershell.exe' "pwsh -File `"$testRoot\start-local.ps1`""),
    (New-TestProcess 11 10 'python.exe' 'python -m worker' 1),
    (New-TestProcess 12 11 'node.exe' 'node child.js' 2),
    (New-TestProcess 13 10 'cs2.exe' 'cs2' 1),
    (New-TestProcess 14 10 'steam.exe' 'steam' 1),
    (New-TestProcess 15 14 'steamwebhelper.exe' 'steam helper' 2),
    (New-TestProcess 20 0 'node.exe' "node `"$testRoot-backup\server.js`""),
    (New-TestProcess 30 0 'llama-server.exe' 'llama-server -m "C:\models\chat model.gguf" --port 8080'),
    (New-TestProcess 31 0 'llama-server.exe' 'llama-server -m "C:\models\chat model.gguf" --port 9090'),
    (New-TestProcess 32 0 'llama-server.exe' 'llama-server -m C:\models\other.gguf --port 8080'),
    (New-TestProcess 40 0 'python.exe' "python `"$testRoot\server.py`""),
    (New-TestProcess 41 40 'pwsh.exe' "pwsh -File `"$testRoot\stop-local.ps1`""),
    (New-TestProcess 50 10 'python.exe' 'python unrelated.py' -1),
    (New-TestProcess 60 999 'python.exe' "`"$testRoot\apps\api\.venv\Scripts\python.exe`" -m uvicorn app.main:app")
)
$models = @([pscustomobject]@{ Path = 'c:/models/chat model.gguf'; Port = 8080 })
$selected = @(Get-LocalStopTargets $fixtures $testRoot $models 41)
Assert-Equal @($selected.ProcessId) @(10, 30, 60, 11, 12) 'Wrong process ownership, parent order, orphan recovery, or ancestor protection.'
Assert-Equal (Test-CheckoutCommand 'node C:/projects/Round Reviewer [test]/server.js' $testRoot) $true 'Forward slash paths were missed.'
Assert-Equal (Test-CheckoutCommand 'node C:\unrelated\server.js' $testRoot) $false 'Unrelated path matched.'
Assert-Equal (Test-LocalContainer ([pscustomobject]@{Names='app';Labels="com.docker.compose.project.working_dir=$testRoot"}) $testRoot) $true 'Owned container was missed.'
Assert-Equal (Test-LocalContainer ([pscustomobject]@{Names='other-csdm-db';Labels="com.docker.compose.project.working_dir=$testRoot-backup"}) $testRoot) $false 'Unrelated container matched.'
Assert-Equal (Test-LocalContainer ([pscustomobject]@{Names='csdm-postgres';Labels=''}) $testRoot) $true 'Legacy recorder database was missed.'

# Exercise failures and preview mode without sending signals to real processes or Docker.
& {
    $script:StopFixture = @(New-TestProcess 900001 0 'python.exe' "python `"$testRoot\server.py`"")
    $script:StopCalls = @()
    $script:StopMode = 'normal'
    function Get-LocalModelSettings { return @() }
    function Get-CimInstance {
        [CmdletBinding()]
        param([string]$ClassName, [string]$Filter)
        if ($script:StopMode -eq 'cim-denied') { throw 'Synthetic CIM access denied' }
        if ($Filter) {
            if ($script:StopMode -eq 'reused') { return New-TestProcess 900001 0 'python.exe' 'python unrelated.py' 20 }
            return $script:StopFixture | Where-Object { "ProcessId = $($_.ProcessId)" -eq $Filter }
        }
        return $script:StopFixture
    }
    function Stop-Process {
        [CmdletBinding()]
        param([int]$Id, [switch]$Force)
        $script:StopCalls += $Id
        if ($script:StopMode -eq 'stop-denied') { throw 'Synthetic stop access denied' }
        $script:StopFixture = @($script:StopFixture | Where-Object { $_.ProcessId -ne $Id })
    }
    function Get-Process { return $null }
    function docker {
        $global:LASTEXITCODE = 0
        if ($args[0] -eq 'ps' -and $script:StopMode -eq 'docker-denied') {
            return '{"ID":"fixture","Names":"csdm-postgres","Labels":""}'
        }
        if ($args[0] -eq 'stop') { $global:LASTEXITCODE = 1; return 'Synthetic Docker stop failure' }
    }
    Invoke-LocalStop -Root $testRoot -WhatIf | Out-Null
    Assert-Equal $script:StopCalls.Count 0 'WhatIf stopped a process.'
    $script:StopMode = 'cim-denied'
    $caught = $false
    try { Invoke-LocalStop -Root $testRoot | Out-Null } catch { $caught = $_.Exception.Message -like '*CIM access denied*' }
    Assert-Equal $caught $true 'CIM inspection failure was swallowed.'
    Assert-Equal $script:StopCalls.Count 0 'Inspection failure still stopped a process.'
    $script:StopMode = 'stop-denied'
    $caught = $false
    try { Invoke-LocalStop -Root $testRoot | Out-Null } catch { $caught = $_.Exception.Message -like '*shutdown incomplete*' }
    Assert-Equal $caught $true 'Process termination failure reported success.'
    $script:StopCalls = @()
    $script:StopMode = 'reused'
    try { Invoke-LocalStop -Root $testRoot | Out-Null } catch { }
    Assert-Equal $script:StopCalls.Count 0 'A reused PID was terminated.'
    $script:StopMode = 'normal'
    Invoke-LocalStop -Root $testRoot | Out-Null
    Assert-Equal @($script:StopCalls) @(900001) 'Owned process was not stopped.'
    Invoke-LocalStop -Root $testRoot | Out-Null
    Assert-Equal $script:StopCalls.Count 1 'Repeated shutdown was not idempotent.'
    $script:StopMode = 'docker-denied'
    $caught = $false
    try { Invoke-LocalStop -Root $testRoot | Out-Null } catch { $caught = $_.Exception.Message -like '*Synthetic Docker stop failure*' }
    Assert-Equal $caught $true 'Docker termination failure reported success.'
    $global:LASTEXITCODE = 0
}
Write-Output 'Stop-script regression checks passed: ownership, descendants, ancestors, PID reuse, preview and failure reporting.'

if ($Live) {
    # Real Windows process test, using a disposable root and no model, app data or Docker.
    & {
        function docker { $global:LASTEXITCODE = 0 }
        function Get-LocalModelSettings { return @() }
        $temporary = Join-Path ([IO.Path]::GetTempPath()) ('rr-stop-test-' + [guid]::NewGuid().ToString('N'))
        New-Item -ItemType Directory -Path $temporary | Out-Null
        $venvPython = (Resolve-Path (Join-Path $PSScriptRoot '../apps/api/.venv/Scripts/python.exe')).Path
        # The venv executable owns a Windows job which can kill its children on exit.
        # Use the base interpreter to reproduce genuinely orphaned app workers.
        $python = & $venvPython -c 'import sys; print(sys._base_executable)'
        if ($LASTEXITCODE -ne 0 -or !(Test-Path -LiteralPath $python)) { throw 'Base Python interpreter was not found.' }
        $workerFile = Join-Path $temporary 'worker.py'
        @'
import pathlib, subprocess, sys, time
if '--child' in sys.argv:
    child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(120)'])
    pathlib.Path(__file__).with_suffix('.pid').write_text(str(child.pid))
else:
    child = subprocess.Popen([sys.executable, __file__, '--child'])
time.sleep(120)
'@ | Set-Content -LiteralPath $workerFile -Encoding utf8
        $parent = $null
        $sentinel = $null
        $owned = @()
        try {
            $sentinel = Start-Process -FilePath $python -ArgumentList '-c "import time; time.sleep(120)"' -PassThru -WindowStyle Hidden
            $parent = Start-Process -FilePath $python -ArgumentList ('"' + $workerFile + '"') -PassThru -WindowStyle Hidden
            $deadline = (Get-Date).AddSeconds(10)
            while (!(Test-Path -LiteralPath (Join-Path $temporary 'worker.pid'))) {
                if ((Get-Date) -gt $deadline) { throw 'Test worker did not start.' }
                Start-Sleep -Milliseconds 100
            }
            $owned = @(Get-LocalStopTargets @(Get-CimInstance Win32_Process) $temporary @())
            if ($owned.Count -lt 3) { throw 'Test did not include the Python launcher and its child tree.' }
            # Reproduce the reported case: the original launcher is gone but its workers remain.
            Stop-Process -Id $parent.Id -Force
            $parent.WaitForExit(5000) | Out-Null
            $survivors = @(Get-LocalStopTargets @(Get-CimInstance Win32_Process) $temporary @())
            if (!$survivors) { throw 'No orphaned workers remained for the shutdown test.' }
            Invoke-LocalStop -Root $temporary -WhatIf
            foreach ($process in $survivors) {
                if (!(Get-Process -Id $process.ProcessId -ErrorAction SilentlyContinue)) { throw 'WhatIf killed a live worker.' }
            }
            Invoke-LocalStop -Root $temporary
            foreach ($process in $owned) {
                if (Get-Process -Id $process.ProcessId -ErrorAction SilentlyContinue) { throw "Worker $($process.ProcessId) survived shutdown." }
            }
            if ($sentinel.HasExited) { throw 'Unrelated sentinel was terminated.' }
            Invoke-LocalStop -Root $temporary
            Write-Output 'Live shutdown passed: owned tree stopped, unrelated process preserved, repeated stop succeeded.'
        } finally {
            # Only clean up processes created by this test, checking their original identity.
            foreach ($process in $owned) {
                $current = Get-CimInstance Win32_Process -Filter "ProcessId = $($process.ProcessId)"
                if ($current -and $current.CreationDate -eq $process.CreationDate) { Stop-Process -Id $process.ProcessId -Force -ErrorAction SilentlyContinue }
            }
            foreach ($process in @($parent, $sentinel)) {
                if ($process -and !$process.HasExited) { & taskkill /PID $process.Id /T /F *> $null }
            }
            $resolved = [IO.Path]::GetFullPath($temporary)
            $temporaryRoot = [IO.Path]::GetFullPath([IO.Path]::GetTempPath()).TrimEnd('\') + '\'
            if ($resolved.StartsWith($temporaryRoot, [StringComparison]::OrdinalIgnoreCase) -and
                (Split-Path -Leaf $resolved).StartsWith('rr-stop-test-')) { Remove-Item -LiteralPath $resolved -Recurse -Force }
            $global:LASTEXITCODE = 0
        }
    }
}
