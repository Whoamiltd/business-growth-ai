# Business Growth AI

Локальное Streamlit-приложение на русском языке для финансовой диагностики малого бизнеса. Расчёты выполняются Python-кодом. Показатель прибыли — оценка до налогов и неучтённых расходов, не бухгалтерская чистая прибыль.

## Запуск в Windows

Откройте PowerShell в папке проекта:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -m streamlit run app.py
```

Откройте `http://localhost:8501`. Если PowerShell запрещает активацию окружения, запустите команды через `\.venv\Scripts\python.exe -m pip ...` и `\.venv\Scripts\python.exe -m streamlit run app.py`.

## OpenRouter

Откройте `.env` и задайте `OPENROUTER_API_KEY` и доступную вам модель `OPENROUTER_MODEL`. Перезапустите Streamlit. Ключ хранится только в локальном `.env`, не вставляйте его в интерфейс и не публикуйте. AI-раздел недоступен без ключа; финансовые расчёты продолжают работать.

Для Streamlit Community Cloud задайте значения в панели **App settings → Secrets**, например:

```toml
OPENROUTER_API_KEY = "ваш ключ"
OPENROUTER_MODEL = "openai/gpt-4o-mini"
```

## Возможности и данные

Профиль сохраняется в `business_growth.db` рядом с приложением. Это локальная база одного экземпляра без авторизации и разделения пользователей. Не используйте её как многопользовательское хранилище. Сброс доступен в боковой панели. Демо содержит вымышленные ориентировочные данные.

## Проверки

```powershell
python -m unittest -v
python -m py_compile app.py calculations.py ai_analyzer.py
```

Раздел «Сценарии роста» показывает каждый вариант отдельно. Сценарий повторных клиентов меняет только долю, не предполагая роста общего количества заказов: для оценки денежного эффекта нужны данные о частоте повторных покупок. Прогресс плана хранится вместе с локальным профилем.
