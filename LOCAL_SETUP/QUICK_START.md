# Запуск безопасной проверки AI Agent Hub в Windows

Этот короткий способ заменяет длинный блок команд. Перед открытием и запуском PowerShell-файла проверяется его SHA-256. Если файл отличается от проверенной версии, запуск прекращается.

## 1. Скачать, проверить и просмотреть скрипт

Открой новое окно PowerShell и вставь одну строку:

```powershell
$s="$HOME\Desktop\check-agent-hub.ps1"; Invoke-WebRequest -Uri "https://raw.githubusercontent.com/vladiksut8-netizen/YouTube-Automation-Toolkit/tools/windows-preflight-20261212/tools/windows/preflight-agent-hub.ps1" -OutFile $s; $h=(Get-FileHash -Algorithm SHA256 $s).Hash.ToLowerInvariant(); if($h -ne "3ba4cbbe2e6cb5ceb730a84219411e0990358685da46d0e6f7786c0dc74b5e40"){Remove-Item $s -ErrorAction SilentlyContinue; throw "SHA-256 mismatch. The script was deleted and must not be run."}; Write-Host "SHA-256 verified." -ForegroundColor Green; notepad $s
```

Скрипт откроется в Блокноте только после успешной проверки контрольной суммы. Если проверка не пройдёт, файл будет удалён и запускать его нельзя.

## 2. Запустить проверку

После просмотра файла в том же PowerShell вставь:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "$HOME\Desktop\check-agent-hub.ps1"
```

## Что проверит скрипт

- наличие Git и Python;
- объём RAM, процессор и свободное место на диске C:;
- клонирование отдельной копии проверенной ветки PR #14 и точный SHA;
- локальные unit tests, validate, plan и offline dry-run;
- состояние Ollama и список уже установленных моделей, если Ollama найдена.

**Скрипт не скачивает и не запускает модель, не использует API-ключи и не меняет GitHub.** Он создаёт новую папку на Рабочем столе. Если Git или Python не найдены, проверка остановится без установки программ.

Контрольная сумма относится к конкретной версии скрипта. При любом изменении скрипта ожидаемый SHA-256 должен быть пересчитан и обновлён в этой инструкции отдельным проверенным изменением.
