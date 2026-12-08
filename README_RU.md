# Неделя 14 — GitHub Actions

## Локальная проверка (VS Code, PowerShell)
Распакуй архив, открой папку week14 целиком. В терминале:

```powershell
python -m pip install -r requirements.txt
python -m pytest -v --cov=shop --cov-fail-under=90
python static_check.py
python -m ruff check shop.py server.py tests static_check.py
```

## GitHub (обязательно для практики)
1. На https://github.com/new создай пустой репозиторий `mini-shop-ci`, без README и .gitignore.
2. В терминале VS Code, из папки week14, выполни:

```powershell
git init
git add .
git commit -m "Initial CI project"
git branch -M main
git remote add origin https://github.com/ТВОЙ_ЛОГИН/mini-shop-ci.git
git push -u origin main
```

Если Git просит имя и почту, укажи свои через `git config user.name "Имя"` и `git config user.email "твоя почта"`.
3. В репозитории открой Actions → Mini Shop CI-CD → последний запуск. Дождись зелёного статуса. Внутри видны Build, Test and coverage, Static analysis, Quality Gate, Test artifacts и Deploy.
4. Actions → Mini Shop CI-CD → Run workflow → отметь demo_fail → Run workflow. Тест суммы специально ожидает 10001 вместо 10000. Quality Gate завершится ошибкой, выпуск не состоится. Сохрани скриншот красного запуска и строки ошибки.
5. Снова Run workflow, убери demo_fail. Тест ожидает правильные 10000, запуск становится зелёным при успешных проверках. Сохрани скриншот. Внизу запуска скачай test-reports и mini-shop-release.
6. Для защиты покажи последовательность зелёный → красный → зелёный. Результаты облачного запуска добавь в отчёт.

GitHub может попросить авторизацию через браузер. Если не установлен Git — установи с https://git-scm.com/download/win. Workflow уже лежит в `.github/workflows/ci.yml`, не удаляй скрытую папку. Реальная публикация в GitHub не выполнена в среде подготовки: требуется твой аккаунт. Deploy — учебная упаковка приложения в ZIP, не размещение на внешнем сервере.

Локальный аналог ошибки (не нужен, если показал облачный запуск):
```powershell
$env:DEMO_FAIL='1'
python -m pytest -v
Remove-Item Env:DEMO_FAIL
python -m pytest -v
```
