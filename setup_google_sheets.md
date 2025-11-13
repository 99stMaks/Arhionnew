# 📊 Инструкция по настройке Google Sheets API

## Шаг 1: Создание проекта в Google Cloud Console

1. Откройте https://console.cloud.google.com/
2. Нажмите на выпадающий список проектов вверху
3. Нажмите "New Project" (Новый проект)
4. Введите название: `archion-bot`
5. Нажмите "Create" (Создать)

## Шаг 2: Включение Google Sheets API

1. В меню слева выберите "APIs & Services" → "Library"
2. В поиске введите "Google Sheets API"
3. Нажмите на "Google Sheets API"
4. Нажмите "Enable" (Включить)
5. Повторите для "Google Drive API" (тоже включите)

## Шаг 3: Создание Service Account

1. В меню слева выберите "APIs & Services" → "Credentials"
2. Нажмите "Create Credentials" → "Service Account"
3. Заполните форму:
   - Service account name: `archion-bot-sa`
   - Service account ID: будет создан автоматически
   - Нажмите "Create and Continue"
4. Выберите роль: "Editor" (или "Basic" → "Editor")
5. Нажмите "Continue"
6. Нажмите "Done"

## Шаг 4: Создание ключа

1. Найдите созданный Service Account в списке
2. Нажмите на email Service Account
3. Перейдите на вкладку "Keys" (Ключи)
4. Нажмите "Add Key" → "Create New Key"
5. Выберите формат: "JSON"
6. Нажмите "Create"
7. Файл JSON будет автоматически скачан

## Шаг 5: Установка ключа

1. Переименуйте скачанный файл в `service_account.json`
2. Скопируйте его в директорию бота:
   ```bash
   cp ~/Downloads/your-project-xxxxx.json /home/ubuntu/code_artifacts/archion_bot/service_account.json
   ```

## Шаг 6: Предоставление доступа к таблице

1. Откройте файл `service_account.json`
2. Найдите поле `"client_email"` (например: `archion-bot-sa@xxxxx.iam.gserviceaccount.com`)
3. Откройте Google Sheets таблицу: https://docs.google.com/spreadsheets/d/1CfcerKqFJokGqhiaFfZthzpOsQBk9oOX_sgE18_1v9E
4. Нажмите "Share" (Поделиться) в правом верхнем углу
5. Вставьте email из `client_email`
6. Выберите права: "Editor" (Редактор)
7. Снимите галочку "Notify people" (не отправлять уведомление)
8. Нажмите "Share" (Поделиться)

## Шаг 7: Проверка

После настройки перезапустите бота:
```bash
cd /home/ubuntu/code_artifacts/archion_bot
./restart_bot.sh
```

В логах должно появиться:
```
✅ Google Sheets подключен успешно
```

## ⚠️ Альтернатива: Локальное хранение

Если не хотите настраивать Google Sheets сейчас, бот будет автоматически использовать локальное хранение в CSV файле. Данные будут сохраняться в `clients_data.csv`

## 🔧 Решение проблем

### Ошибка: "Credentials file not found"
- Убедитесь что файл называется точно `service_account.json`
- Проверьте путь: `/home/ubuntu/code_artifacts/archion_bot/service_account.json`

### Ошибка: "Permission denied" при доступе к таблице
- Убедитесь что добавили email Service Account в права доступа таблицы
- Проверьте что выбрана роль "Editor"

### Ошибка: "API not enabled"
- Убедитесь что включили Google Sheets API и Google Drive API в проекте
