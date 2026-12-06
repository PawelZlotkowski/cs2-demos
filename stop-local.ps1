# Stop this checkout's app/recorder processes, configured model servers and containers.
# Shared Windows services, Steam/CS2, Docker Desktop and Tailscale stay running.
[CmdletBinding(SupportsShouldProcess)]
param()

function ConvertTo-LocalPath([string]$Path) {
    return $Path.Replace('\', '/').TrimEnd('/').ToLowerInvariant()
}

function Test-CheckoutCommand([string]$CommandLine, [string]$Root) {
    $pattern = '(?i)(?:^|[\s"''=])' + [regex]::Escape((ConvertTo-LocalPath $Root)) + '(?:/|[\s"'']|$)'
    return $CommandLine.Replace('\', '/') -match $pattern
}

function Get-LocalModelSettings([string]$Root) {
    $settings = @{}
    $envFile = Join-Path $Root 'apps/api/.env'
    if (Test-Path -LiteralPath $envFile) {
        foreach ($line in Get-Content -LiteralPath $envFile) {
            if ($line -match '^\s*(RR_LLAMA_MODEL_FILE|RR_EMBED_MODEL_FILE|RR_LLM_BASE_URL|RR_EMBED_URL)\s*=\s*(.*?)\s*$') {
                $settings[$matches[1]] = $matches[2].Trim('"', "'")
            }
        }
    }
    foreach ($key in @('RR_LLAMA_MODEL_FILE', 'RR_EMBED_MODEL_FILE', 'RR_LLM_BASE_URL', 'RR_EMBED_URL')) {
        $value = [Environment]::GetEnvironmentVariable($key)
        if ($null -ne $value) { $settings[$key] = $value }
    }
    foreach ($spec in @(
        @('RR_LLAMA_MODEL_FILE', 'RR_LLM_BASE_URL', 'http://127.0.0.1:8080/v1'),
        @('RR_EMBED_MODEL_FILE', 'RR_EMBED_URL', 'http://127.0.0.1:8081/v1')
    )) {
        if (!$settings[$spec[0]]) { continue }
        $url = $spec[2]
        if ($settings[$spec[1]]) { $url = $settings[$spec[1]] }
        $endpoint = [uri]$url
        if ($endpoint.Host -notin @('localhost', '127.0.0.1', '[::1]', '::1')) { continue }
        [pscustomobject]@{ Path = ConvertTo-LocalPath $settings[$spec[0]]; Port = $endpoint.Port }
    }
}

function Test-LocalModel($Process, [object[]]$Models) {
    if ($Process.Name -ne 'llama-server.exe') { return $false }
    $command = [string]$Process.CommandLine
    if ($command -notmatch '(?:^|\s)(?:-m|--model)(?:\s+|=)(?:"([^"]+)"|(\S+))') { return $false }
    $modelPath = ConvertTo-LocalPath ($matches[1] + $matches[2])
    $modelPort = 8080
    if ($command -match '(?:^|\s)--port(?:\s+|=)"?(\d+)(?:"|\s|$)') { $modelPort = [int]$matches[1] }
    return @($Models | Where-Object { $_.Path -eq $modelPath -and $_.Port -eq $modelPort }).Count -gt 0
}

function Get-LocalStopTargets([object[]]$Processes, [string]$Root, [object[]]$Models, [int]$CallerId = $PID) {
    $byId = @{}
    foreach ($process in $Processes) { $byId[[int]$process.ProcessId] = $process }
    $keep = @{}
    $ancestorId = $CallerId
    while ($ancestorId -and !$keep.ContainsKey($ancestorId)) {
        $keep[$ancestorId] = $true
        $ancestorId = [int]$byId[$ancestorId].ParentProcessId
    }
    $protectedNames = @('steam.exe', 'steamwebhelper.exe', 'cs2.exe', 'Docker Desktop.exe', 'com.docker.backend.exe', 'tailscale.exe', 'tailscaled.exe', 'postgres.exe', 'pg_ctl.exe')
    $runtimeNames = @('python.exe', 'pythonw.exe', 'uvicorn.exe', 'node.exe', 'powershell.exe', 'pwsh.exe', 'llama-server.exe')
    $selected = @{}
    foreach ($process in $Processes) {
        $processId = [int]$process.ProcessId
        if ($keep.ContainsKey($processId)) { continue }
        if (($process.Name -in $runtimeNames -and (Test-CheckoutCommand ([string]$process.CommandLine) $Root)) -or
            (Test-LocalModel $process $Models)) {
            $selected[$processId] = $process
        }
    }
    # Include workers whose command line has only relative paths (Next.js and Python children).
    do {
        $added = $false
        foreach ($process in $Processes) {
            $processId = [int]$process.ProcessId
            $parentId = [int]$process.ParentProcessId
            if ($selected.ContainsKey($processId) -or $keep.ContainsKey($processId) -or $process.Name -in $protectedNames) { continue }
            if ($selected.ContainsKey($parentId) -and $process.CreationDate -ge $selected[$parentId].CreationDate) {
                $selected[$processId] = $process
                $added = $true
            }
        }
    } while ($added)
    # Stop parents before their workers, so a supervisor cannot restart a stopped worker.
    $selected.Values | Sort-Object {
        $depth = 0
        $seen = @{}
        $parentId = [int]$_.ParentProcessId
        while ($selected.ContainsKey($parentId) -and !$seen.ContainsKey($parentId)) {
            $seen[$parentId] = $true
            $depth++
            $parentId = [int]$selected[$parentId].ParentProcessId
        }
        $depth
    }, ProcessId
}

function Test-LocalContainer($Container, [string]$Root) {
    # This exact legacy database name is also explicitly reused by start-labeler.ps1.
    if ($Container.Names -eq 'csdm-postgres') { return $true }
    foreach ($label in ([string]$Container.Labels -split ',')) {
        if ($label -match '^com\.docker\.compose\.project\.working_dir=(.*)$') {
            return (ConvertTo-LocalPath $matches[1]) -eq (ConvertTo-LocalPath $Root)
        }
    }
    return $false
}

function Invoke-LocalStop {
    [CmdletBinding(SupportsShouldProcess)]
    param([string]$Root = $PSScriptRoot)
    $ErrorActionPreference = 'Stop'
    $models = @(Get-LocalModelSettings $Root)
    # Fail before any changes if Windows does not allow process inspection.
    $processes = @(Get-CimInstance Win32_Process -ErrorAction Stop)
    $targets = @(Get-LocalStopTargets $processes $Root $models)
    $failures = @()
    foreach ($target in $targets) {
        $processId = [int]$target.ProcessId
        $current = Get-CimInstance Win32_Process -Filter "ProcessId = $processId" -ErrorAction Stop
        # A PID can be reused after a parent exits. Never terminate its replacement.
        if (!$current -or $current.CreationDate -ne $target.CreationDate -or $current.CommandLine -ne $target.CommandLine) { continue }
        if (!$PSCmdlet.ShouldProcess("$($target.Name) (PID $processId)", 'Stop process')) { continue }
        try {
            Stop-Process -Id $processId -Force -ErrorAction Stop
            $remaining = Get-Process -Id $processId -ErrorAction SilentlyContinue
            if ($remaining) { $remaining | Wait-Process -Timeout 10 -ErrorAction Stop }
            Write-Output "Stopped $($target.Name) (PID $processId)."
        } catch {
            $current = Get-CimInstance Win32_Process -Filter "ProcessId = $processId" -ErrorAction Stop
            if ($current -and $current.CreationDate -eq $target.CreationDate) {
                $failures += "PID ${processId}: $($_.Exception.Message)"
            }
        }
    }
    if (Get-Command docker -ErrorAction SilentlyContinue) {
        # Windows PowerShell 5 treats native stderr as errors: inspect the exit code explicitly.
        $ErrorActionPreference = 'Continue'
        $listing = @(& docker ps --format '{{json .}}' 2>&1)
        $dockerCode = $LASTEXITCODE
        $ErrorActionPreference = 'Stop'
        if ($dockerCode -ne 0) {
            Write-Warning 'Docker is unavailable; container status could not be checked.'
        } else {
            $containers = @($listing | ForEach-Object { $_ | ConvertFrom-Json } | Where-Object { Test-LocalContainer $_ $Root })
            foreach ($container in $containers) {
                if (!$PSCmdlet.ShouldProcess($container.Names, 'Stop Docker container')) { continue }
                $ErrorActionPreference = 'Continue'
                $output = @(& docker stop $container.ID 2>&1)
                $dockerCode = $LASTEXITCODE
                $ErrorActionPreference = 'Stop'
                if ($dockerCode -ne 0) { $failures += "Container $($container.Names): $($output -join ' ')" }
                else { Write-Output "Stopped container $($container.Names)." }
            }
        }
    }
    if ($WhatIfPreference) {
        if (!$targets) { Write-Output 'No matching local app, recorder or model processes were found.' }
        return
    }
    $remaining = @(Get-LocalStopTargets @(Get-CimInstance Win32_Process -ErrorAction Stop) $Root $models)
    if ($remaining) { $failures += "Processes still running: $($remaining.ProcessId -join ', ')." }
    if ($failures) { throw "Local shutdown incomplete: $($failures -join ' ')" }
    Write-Output 'No matching local app, recorder or model processes are running. Shared Windows services were left running.'
}

if ($MyInvocation.InvocationName -ne '.') { Invoke-LocalStop -WhatIf:$WhatIfPreference }
