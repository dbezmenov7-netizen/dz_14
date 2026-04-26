# ДЗ_14 — Загрузка файлов в облако

Скрипты для автоматического запуска `homework_solution.py` и загрузки результата (`clean_result.xlsx`) на Google Drive и Яндекс Диск.

## Файлы

| Файл | Описание |
|------|----------|
| `upload_to_gdrive.py` | Загрузка на Google Drive |
| `upload_to_yadisk.py` | Загрузка на Яндекс Диск |
| `upload_and_run.py` | Оба облака в одном скрипте (с флагом `--target`) |

## Установка зависимостей

```bash
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib requests
```

## Настройка

### Google Drive
1. Создай проект в [Google Cloud Console](https://console.cloud.google.com/)
2. Включи Google Drive API
3. Скачай `oauth_client.json` и положи в папку `env/`
4. При первом запуске откроется браузер для авторизации — токен сохранится в `env/token.json`

### Яндекс Диск
1. Получи OAuth-токен на [oauth.yandex.ru](https://oauth.yandex.ru/)
2. Сохрани токен в файл `env/yadisk_token.txt`

### Структура папки `env/`
```
env/
├── oauth_client.json   # OAuth-ключ Google (скачать из Google Cloud Console)
├── token.json          # Генерируется автоматически после первой авторизации
└── yadisk_token.txt    # OAuth-токен Яндекс Диска
```

> Папка `env/` добавлена в `.gitignore` — токены и ключи не попадают в репозиторий.

## Запуск

```bash
# Только Google Drive
python3 upload_to_gdrive.py

# Только Яндекс Диск
python3 upload_to_yadisk.py

# Оба облака сразу
python3 upload_and_run.py --target both

# Выбор конкретного облака
python3 upload_and_run.py --target gdrive
python3 upload_and_run.py --target yadisk
```

## Как работает

1. Запускает `../ДЗ_13/homework_solution.py` — генерирует `clean_result.xlsx`
2. Загружает файл в папку `ДЗ_14` на выбранном облачном диске
