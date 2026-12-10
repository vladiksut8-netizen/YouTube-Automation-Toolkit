# Локальная проверка на Windows

Эта инструкция предназначена для запуска в **новом окне Windows PowerShell**. Она клонирует отдельную копию PR #14 в папку `YouTube-Automation-Toolkit-PR14`, поэтому существующую рабочую папку не изменяет.

## Команда

Скопируй весь блок и вставь в PowerShell:

```powershell
cd $HOME

git clone --single-branch --branch fix/github-issue-url-provenance-20261210 https://github.com/vladiksut8-netizen/YouTube-Automation-Toolkit.git YouTube-Automation-Toolkit-PR14

cd .\YouTube-Automation-Toolkit-PR14

Write-Host "`n=== COMMIT ==="
git rev-parse HEAD

Write-Host "`n=== PYTHON ==="
python --version

Write-Host "`n=== LOCAL TESTS ==="
python -m unittest discover -s tests -v

Write-Host "`n=== OLLAMA ==="
ollama --version

Write-Host "`n=== INSTALLED MODELS ==="
ollama list

Write-Host "`n=== RAM ==="
Get-CimInstance Win32_ComputerSystem | Select-Object @{Name="RAM_GB";Expression={[math]::Round($_.TotalPhysicalMemory/1GB,1)}}

Write-Host "`n=== FREE DISK SPACE ==="
Get-PSDrive C | Select-Object Name,@{Name="Free_GB";Expression={[math]::Round($_.Free/1GB,1)}}

Write-Host "`n=== CPU ==="
Get-CimInstance Win32_Processor | Select-Object Name,NumberOfCores,NumberOfLogicalProcessors
```

## Что проверить в результате

- В секции COMMIT ожидается SHA `23dfe88fb32246e37d6a5c858d1060b3f5bea08a`, если ветка PR #14 не менялась.
- В LOCAL TESTS должны завершиться все тесты без ошибок.
- `ollama list` покажет только уже установленные модели. Ничего скачивать или запускать пока не нужно.
- Если команда сообщает, что папка `YouTube-Automation-Toolkit-PR14` уже существует, не удаляй её. Пришли сообщение PowerShell — выберем другое безопасное имя папки.

После выполнения пришли вывод PowerShell. По нему проверим компьютер и выберем безопасный следующий шаг для локального теста Qwen.
