# Запуск безопасной проверки AI Agent Hub в Windows

Этот короткий способ заменяет длинный блок команд. Он загружает PowerShell-скрипт в папку Desktop, после чего ты можешь открыть его в Блокноте и посмотреть содержимое перед запуском.

## 1. Скачать скрипт

Открой новое окно PowerShell и вставь одну строку:

```powershell
$s="$HOME\Desktop\check-agent-hub.ps1"; Invoke-WebRequest -Uri "https://raw.githubusercontent.com/vladiksut8-netizen/YouTube-Automation-Toolkit/tools/windows-preflight-20261212/tools/windows/preflight-agent-hub.ps1" -OutFile $s; notepad $s
```

В Блокноте откроется файл. Это обычный текст PowerShell; пока просто закрой Блокнот после просмотра.

## 2. Запустить проверку

В том же PowerShell вставь:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "$HOME\Desktop\check-agent-hub.ps1"
```

Скрипт:
- проверит наличие Git и Python;
- покажет RAM, процессор и свободное место на диске C:;
- клонирует отдельную копию проверенной ветки PR #14 на точном SHA;
- запустит локальные unit tests, validate, plan и offline dry-run;
- покажет состояние Ollama и список уже установленных моделей, если Ollama найдена.

**Скрипт не скачивает и не запускает модель, не использует API-ключи и не меняет GitHub.** Он создаёт новую папку на Рабочем столе. Если Git или Python не найдены, проверка остановится без установки программ.
