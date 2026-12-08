# Mini Shop — практические работы №14 и №15

Один проект для CI/CD и комплексного тестирования мини-магазина. В приложении можно просматривать каталог, искать товары без учёта регистра и рассчитывать сумму заказа для количества от 1 до 10. Те же операции доступны через `GET /api/products` и `POST /api/order`.

## Запуск магазина

Выполните команды из папки `week14`. Для запуска приложения достаточно Python 3.12.

```powershell
python server.py
```

Откройте `http://127.0.0.1:8000`. Ссылка **Работа №15** на главной ведёт на `/qa`, где показаны результаты 20 тест-кейсов, покрытие, время ответа и исправленный дефект.

## Запуск всех проверок

```powershell
python -m pip install -r requirements.txt
python -m playwright install --only-shell chromium
python ci.py
```

Pipeline запускает 20 тестов работы №15 и проверку новой страницы, измеряет покрытие `shop.py`, `server.py` и `qa.py` и выполняет статический анализ AST и Ruff. Quality Gate требует успешного прохождения проверок и покрытия строк не ниже 90%. При успехе создаётся `reports/current/release.zip` с магазином и страницей результатов.

Для демонстрации отказа и восстановления выполните три прогона.

```powershell
python ci.py --reports-dir reports/current/baseline
python ci.py --demo-fail --reports-dir reports/current/demo-fail
python ci.py --reports-dir reports/current/restored
```

Во втором прогоне TC-04 намеренно ожидает 10 001 KZT при фактической сумме 10 000 KZT. Pipeline завершится с кодом 1, а `demo-fail` сохранит отчёты без `release.zip`. Третий прогон восстановит штатное ожидание.

## GitHub Actions

Workflow `.github/workflows/ci.yml` запускает тот же `ci.py` при push, pull request и ручном запуске. Для демонстрации в GitHub используйте **Actions → Mini Shop CI-CD → Run workflow** и включите `demo_fail` для ошибочного прогона. Артефакт `test-reports` доступен и при отказе Quality Gate. Артефакт `mini-shop-release` загружается при успешном push или ручном запуске. Для уведомлений об исходах можно использовать настройки GitHub Actions в аккаунте.

## Отчёт и результаты

- [Общий отчёт №14–15 на казахском](Report_14_15_KZ.docx) содержит план, 20 тест-кейсов, схему CI/CD, результаты, описание дефекта и решение о готовности релиза.
- [Доказательства локальных прогонов](reports/labs-14-15/) содержат результаты Quality Gate, JUnit XML, покрытие, метрики производительности и журналы анализа.
