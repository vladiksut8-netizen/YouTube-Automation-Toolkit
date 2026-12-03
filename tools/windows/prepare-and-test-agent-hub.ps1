# Windows test helper for the local AI Agent Hub.
# Downloads the project into a new timestamped Desktop folder and runs checks.
# Does not change GitHub, upload files, or use API tokens.

$ErrorActionPreference = "Stop"
$branch = "tools/windows-agent-hub-check"
$repoZip = "https://github.com/vladiksut8-netizen/YouTube-Automation-Toolkit/archive/refs/heads/$branch.zip"
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$work = Join-Path ([Environment]::GetFolderPath("Desktop")) "AI-Hub-Test-$stamp"
$zip = Join-Path $env:TEMP "AI-Hub-$stamp.zip"

function Invoke-Check {
    param([string]$Label, [scriptblock]$Command)
    Write-Host ""
    Write-Host "=== $Label ===" -ForegroundColor Cyan
    & $Command
    if ($LASTEXITCODE -ne 0) {
        throw "$Label failed (exit code $LASTEXITCODE)."
    }
}

try {
    Write-Host "1/8 Downloading project from GitHub..."
    Invoke-WebRequest -Uri $repoZip -OutFile $zip -UseBasicParsing

    Write-Host "2/8 Extracting into $work ..."
    New-Item -ItemType Directory -Path $work -Force | Out-Null
    Expand-Archive -Path $zip -DestinationPath $work -Force
    $project = Get-ChildItem $work -Directory | Select-Object -First 1
    if (-not $project) { throw "The project archive did not contain a folder." }
    Set-Location $project.FullName

    Invoke-Check "3/8 Python version" { python --version }
    Invoke-Check "4/8 Unit tests" { python -m unittest discover -s tests -v }
    Invoke-Check "5/8 Validate sample task" { python -m agent_hub validate examples/sample_task.json }
    Invoke-Check "6/8 Build task plan" { python -m agent_hub plan examples/sample_task.json }
    Invoke-Check "7/8 Safe dry-run" { python -m agent_hub run examples/sample_task.json --dry-run }

    Write-Host ""
    Write-Host "=== 8/8 Local Ollama check ===" -ForegroundColor Cyan
    ollama list
    if ($LASTEXITCODE -ne 0) { throw "Could not run ollama list. Check that Ollama is installed and running." }
    python -m agent_hub run examples/sample_task.json --ollama --model llama2
    if ($LASTEXITCODE -ne 0) { throw "The local llama2 test failed. Earlier checks may still have passed." }

    Write-Host ""
    Write-Host "ALL CHECKS PASSED" -ForegroundColor Green
    Write-Host "Project folder: $($project.FullName)"
}
catch {
    Write-Host ""
    Write-Host "CHECK STOPPED: $_" -ForegroundColor Red
    Write-Host "Send a screenshot of this PowerShell window; do not share passwords or tokens."
}
finally {
    if (Test-Path $zip) { Remove-Item $zip -Force }
}