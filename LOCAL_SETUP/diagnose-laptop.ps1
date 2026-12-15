# Windows laptop diagnostics
# Read-only checks: this script does not install, download, delete, or launch AI models.

Write-Host "`n=== SYSTEM ==="
Get-CimInstance Win32_ComputerSystem |
    Select-Object Manufacturer, Model,
        @{Name="RAM_GB"; Expression={[math]::Round($_.TotalPhysicalMemory / 1GB, 2)}} |
    Format-List

Write-Host "`n=== CPU ==="
Get-CimInstance Win32_Processor |
    Select-Object Name, NumberOfCores, NumberOfLogicalProcessors |
    Format-List

Write-Host "`n=== WINDOWS ==="
Get-CimInstance Win32_OperatingSystem |
    Select-Object Caption, OSArchitecture |
    Format-List

Write-Host "`n=== DISK C: ==="
Get-PSDrive C |
    Select-Object Name,
        @{Name="Free_GB"; Expression={[math]::Round($_.Free / 1GB, 2)}} |
    Format-List

Write-Host "`n=== PYTHON ==="
if (Get-Command python -ErrorAction SilentlyContinue) {
    python --version
} else {
    Write-Host "Python not found"
}

Write-Host "`n=== GIT ==="
if (Get-Command git -ErrorAction SilentlyContinue) {
    git --version
} else {
    Write-Host "Git not found"
}

Write-Host "`n=== OLLAMA ==="
if (Get-Command ollama -ErrorAction SilentlyContinue) {
    ollama --version
    ollama list
} else {
    Write-Host "Ollama not found"
}

Write-Host "`n=== DIAGNOSTICS COMPLETE ==="
