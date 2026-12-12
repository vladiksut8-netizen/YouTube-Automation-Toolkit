# Safe Windows preflight for the AI Agent Hub.
# Clones the reviewed PR #14 branch into a fresh Desktop folder,
# verifies the exact commit, runs offline checks, and inspects Ollama.
# It never downloads or starts a model and never reads or sends API keys.

$ErrorActionPreference = "Stop"
$repoUrl = "https://github.com/vladiksut8-netizen/YouTube-Automation-Toolkit.git"
$branch = "fix/github-issue-url-provenance-20261210"
$expectedSha = "23dfe88fb32246e37d6a5c858d1060b3f5bea08a"
$desktop = [Environment]::GetFolderPath("Desktop")
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$work = Join-Path $desktop "AI-Hub-Preflight-$stamp"

function Invoke-NativeCheck {
    param([string]$Label, [scriptblock]$Command)
    Write-Host "`n=== $Label ===" -ForegroundColor Cyan
    & $Command
    if ($LASTEXITCODE -ne 0) {
        throw "$Label failed (exit code $LASTEXITCODE)."
    }
}

try {
    Write-Host "AI Agent Hub: safe local preflight"
    Write-Host "A new folder will be created: $work"

    if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
        throw "Git was not found. Stop here and report this message; do not install anything yet."
    }
    if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
        throw "Python was not found. Stop here and report this message; do not install anything yet."
    }

    Invoke-NativeCheck "Git version" { git --version }
    Invoke-NativeCheck "Python version" { python --version }

    Write-Host "`n=== HARDWARE ===" -ForegroundColor Cyan
    Get-CimInstance Win32_ComputerSystem |
        Select-Object @{Name="RAM_GB";Expression={[math]::Round($_.TotalPhysicalMemory/1GB,1)}}
    Get-CimInstance Win32_Processor |
        Select-Object Name,NumberOfCores,NumberOfLogicalProcessors
    Get-PSDrive C |
        Select-Object Name,@{Name="Free_GB";Expression={[math]::Round($_.Free/1GB,1)}}

    Write-Host "`n=== CLONE REVIEWED BRANCH ===" -ForegroundColor Cyan
    git clone --single-branch --branch $branch $repoUrl $work
    if ($LASTEXITCODE -ne 0) { throw "Git clone failed (exit code $LASTEXITCODE)." }

    $actualSha = (git -C $work rev-parse HEAD).Trim()
    if ($LASTEXITCODE -ne 0) { throw "Could not read the cloned commit SHA." }
    Write-Host "Expected: $expectedSha"
    Write-Host "Actual:   $actualSha"
    if ($actualSha -ne $expectedSha) {
        throw "The cloned branch is not at the expected reviewed commit. No tests were run."
    }

    Invoke-NativeCheck "Local unit tests" { python -m unittest discover -s (Join-Path $work "tests") -v }
    Push-Location $work
    try {
        Invoke-NativeCheck "Validate sample task" { python -m agent_hub validate examples/sample_task.json }
        Invoke-NativeCheck "Build task plan" { python -m agent_hub plan examples/sample_task.json }
        Invoke-NativeCheck "Offline dry-run" { python -m agent_hub run examples/sample_task.json --dry-run }
    }
    finally {
        Pop-Location
    }

    Write-Host "`n=== OLLAMA STATUS (NO MODEL WILL BE STARTED) ===" -ForegroundColor Cyan
    if (Get-Command ollama -ErrorAction SilentlyContinue) {
        ollama --version
        Write-Host "`nInstalled local models:"
        ollama list
        if ($LASTEXITCODE -ne 0) {
            Write-Host "Ollama command exists, but its local service/list check failed. This is not a model test." -ForegroundColor Yellow
        }
    }
    else {
        Write-Host "Ollama command was not found. No installation was attempted." -ForegroundColor Yellow
    }

    Write-Host "`nPREFLIGHT FINISHED. No model was downloaded or invoked." -ForegroundColor Green
    Write-Host "Project folder: $work"
}
catch {
    Write-Host "`nPREFLIGHT STOPPED: $_" -ForegroundColor Red
    Write-Host "Keep the folder and send the exact text of this message. Do not share passwords or tokens."
}
