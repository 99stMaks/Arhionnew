# ⚡ Быстрое развертывание бота "Архион строй"

Краткое руководство для быстрого развертывания бота на облачной платформе.

---

## 🎯 Railway (Рекомендуется)

**Время развертывания: ~5 минут**

### Шаги:

1. **Загрузите код на GitHub:**
   ```bash
   cd /home/ubuntu/code_artifacts/archion_bot
   git add .
   git commit -m "Ready for deployment"
   git push
   ```

2. **Войдите на [Railway.app](https://railway.app/)**
   - Войдите через GitHub

3. **Создайте проект:**
   - "New Project" → "Deploy from GitHub repo"
   - Выберите репозиторий `archion-telegram-bot`

4. **Добавьте переменные окружения:**
   - Откройте "Variables"
   - Добавьте:
     - `TELEGRAM_TOKEN` = ваш токен от @BotFather
     - `GEMINI_API_KEY` = ваш ключ от Google AI Studio
     - `GOOGLE_SHEETS_ID` = ID вашей таблицы

5. **Готово!** 🎉
   - Railway автоматически развернет бота
   - Проверьте логи: должно быть "✅ Бот запущен"
   - Напишите боту `/start` в Telegram

---

## 🎨 Render.com (Бесплатно навсегда)

**Время развертывания: ~5 минут**

### Шаги:

1. **Загрузите код на GitHub** (см. Railway выше)

2. **Войдите на [Render.com](https://render.com/)**

3. **Создайте Worker:**
   - "New +" → "Background Worker"
   - Подключите GitHub репозиторий

4. **Заполните настройки:**
   ```
   Name: archion-bot
   Build Command: pip install -r requirements.txt
   Start Command: python3 bot.py
   ```

5. **Добавьте переменные окружения:**
   - `TELEGRAM_TOKEN`
   - `GEMINI_API_KEY`
   - `GOOGLE_SHEETS_ID`

6. **"Create Worker"** → Готово! 🎉

⚠️ **Примечание:** Бот будет засыпать после 15 минут неактивности на бесплатном тарифе.

---

## 🪂 Fly.io (Продвинутый)

**Время развертывания: ~10 минут**

### Шаги:

1. **Установите Fly CLI:**
   ```bash
   curl -L https://fly.io/install.sh | sh
   ```

2. **Войдите:**
   ```bash
   flyctl auth login
   ```

3. **Создайте приложение:**
   ```bash
   cd /home/ubuntu/code_artifacts/archion_bot
   flyctl launch --no-deploy
   ```
   
   Ответьте:
   - App name: `archion-bot-уникальное-имя`
   - Region: выберите ближайший
   - PostgreSQL: **No**
   - Redis: **No**

4. **Добавьте переменные:**
   ```bash
   flyctl secrets set TELEGRAM_TOKEN="ваш_токен"
   flyctl secrets set GEMINI_API_KEY="ваш_ключ"
   flyctl secrets set GOOGLE_SHEETS_ID="ваш_ID"
   ```

5. **Разверните:**
   ```bash
   flyctl deploy
   ```

6. **Проверьте логи:**
   ```bash
   flyctl logs
   ```

---

## 🐳 Docker (Локально или VPS)

Если у вас есть свой сервер или хотите запустить локально:

```bash
cd /home/ubuntu/code_artifacts/archion_bot

# Создайте .env файл с вашими ключами
cp .env.example .env
nano .env  # заполните своими ключами

# Соберите и запустите
docker build -t archion-bot .
docker run -d --name archion-bot --env-file .env archion-bot

# Проверьте логи
docker logs -f archion-bot
```

---

## 📊 Сравнение платформ

| Платформа | Цена | Засыпает? | Скорость деплоя | Рекомендация |
|-----------|------|-----------|-----------------|--------------|
| **Railway** | $5/мес | ❌ Нет | ⚡ Быстро | ⭐⭐⭐⭐⭐ Лучший |
| **Render** | Бесплатно | ✅ Да (15 мин) | ⚡ Быстро | ⭐⭐⭐⭐ Хорошо |
| **Fly.io** | Бесплатно* | ❌ Нет | ⚡⚡ Средне | ⭐⭐⭐⭐ Хорошо |
| **Docker** | Зависит | ❌ Нет | ⚡⚡⚡ Медленно | ⭐⭐⭐ Для опытных |

*Требует привязку карты

---

## ✅ Чеклист перед деплоем

- [ ] Код загружен на GitHub
- [ ] `.env` НЕ добавлен в Git (проверьте `.gitignore`)
- [ ] Все переменные окружения готовы:
  - [ ] `TELEGRAM_TOKEN`
  - [ ] `GEMINI_API_KEY`
  - [ ] `GOOGLE_SHEETS_ID`
- [ ] Протестировали бота локально
- [ ] Выбрали платформу для деплоя

---

## 🔍 Проверка после деплоя

1. **Проверьте логи** - должно быть: `✅ Бот запущен и готов к работе!`
2. **Напишите боту** `/start` в Telegram
3. **Попробуйте диалог** - бот должен отвечать
4. **Проверьте Google Sheets** - данные должны сохраняться

---

## 🆘 Если что-то не работает

### Бот не отвечает:
- Проверьте логи платформы
- Убедитесь что все переменные окружения добавлены
- Проверьте что токен правильный

### Ошибка "Module not found":
- Убедитесь что `requirements.txt` содержит все зависимости
- Перезапустите деплой

### Google Sheets не сохраняет:
- Данные сохраняются локально в `leads_backup/`
- Настройте Service Account (см. [DEPLOYMENT_GUIDE_RU.md](DEPLOYMENT_GUIDE_RU.md))

---

## 📚 Подробная документация

Для детальных инструкций см. [DEPLOYMENT_GUIDE_RU.md](DEPLOYMENT_GUIDE_RU.md)

---

**Удачи с деплоем!** 🚀

Последнее обновление: 5 ноября 2025
