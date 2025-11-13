# 🤖 Руководство по управлению ботом "Архион строй"

**Дата последнего обновления:** 30 октября 2025  
**Версия:** 2.1 (с автоматическим перезапуском)

---

## ✅ Текущий статус

### Что работает:
- ✅ **Бот полностью работает** и отвечает на сообщения
- ✅ **Supervisor запущен** - бот перезапустится автоматически при сбое
- ✅ **Сохранение данных работает**:
  - Локально: `leads_backup/leads.csv` и `leads_backup/leads.jsonl`
  - Google Sheets: автоматически при наличии OAuth токенов
- ✅ **Исправлены предыдущие проблемы**:
  - Нет повторяющихся приветствий
  - Бот помнит контекст диалога
  - Не задает повторные вопросы
- ✅ **Работает на Gemini AI 2.0 Flash** - быстрые и качественные ответы

---

## 🎮 Управление ботом

### Основные команды

```bash
cd /home/ubuntu/code_artifacts/archion_bot

# Проверить статус бота
./botctl.sh status

# Запустить бота (если не запущен)
./botctl.sh start

# Остановить бота
./botctl.sh stop

# Перезапустить бота
./botctl.sh restart

# Смотреть логи в реальном времени
./botctl.sh logs
```

### Пример вывода статуса

```
=== Archion Bot Status ===

✅ Supervisor: Running (PID: 782)
✅ Bot: Running (PID: 795)

Process info:
    PID    PPID     ELAPSED CMD
    795     782       00:07 python3 bot.py

Log file: bot.log
Last 5 lines:
...
```

---

## 📊 Просмотр лидов

### CSV файл (удобно для Excel/Google Sheets)

```bash
# Посмотреть все лиды
cat leads_backup/leads.csv

# Открыть в Excel/LibreOffice
libreoffice leads_backup/leads.csv

# Скопировать на компьютер через SCP
scp ubuntu@server:/home/ubuntu/code_artifacts/archion_bot/leads_backup/leads.csv ~/Downloads/
```

**Формат CSV:** Дата, User ID, Имя, Телефон, Username, Участок, Проект, Площадь, и т.д.

### JSONL файл (полные данные с историей)

```bash
# Посмотреть последние 5 лидов
tail -n 5 leads_backup/leads.jsonl | python3 -m json.tool

# Посчитать количество лидов
wc -l leads_backup/leads.jsonl

# Найти лиды по имени
grep "Нелли" leads_backup/leads.jsonl
```

### Google Sheets

Если Google OAuth настроен, данные автоматически синхронизируются с Google Таблицей:

**Sheet ID:** `1CfcerKqFJokGqhiaFfZthzpOsQBk9oOX_sgE18_1v9E`

**Ссылка:** https://docs.google.com/spreadsheets/d/1CfcerKqFJokGqhiaFfZthzpOsQBk9oOX_sgE18_1v9E/edit

---

## 🔍 Проверка работы бота

### Быстрый тест

1. Откройте Telegram и найдите бота: `@archion_stroy_bot` (или как он называется)
2. Напишите `/start`
3. Ожидаемый ответ: Приветствие от Александра (менеджер)

### Полный тест (5 минут)

1. **Приветствие:**
   - Напишите `/start`
   - Бот должен поприветствовать ОДИН РАЗ
   - Назвать свое имя (Александр)

2. **Имя клиента:**
   - Скажите ваше имя (например: "Меня зовут Иван")
   - Бот должен запомнить имя

3. **Участок:**
   - Ответьте на вопрос про участок ("Да, есть" или "Нет, помогите найти")
   - Бот НЕ должен снова спрашивать про участок

4. **Проверка памяти:**
   - Продолжите диалог
   - Бот НЕ должен повторно приветствовать
   - Бот НЕ должен задавать уже заданные вопросы

5. **Проверка данных:**
   - После диалога проверьте файл `leads_backup/leads.csv`
   - Должна появиться новая строка с вашими данными

---

## 📝 Логи и отладка

### Смотреть логи

```bash
# Последние 50 строк
tail -n 50 bot.log

# В реальном времени
tail -f bot.log

# Только ошибки
grep ERROR bot.log

# Только сообщения от пользователей
grep "Сообщение от" bot.log
```

### Что искать в логах

**Хорошие признаки:**
- `✅ Бот запущен и готов к работе!`
- `Сообщение от username: текст`
- `💾 Данные клиента сохранены локально`
- `Прогресс для username: X% | Этап: STAGE`

**Проблемы:**
- `ERROR` - ошибка в коде
- `❌` - что-то пошло не так
- `Connection refused` - проблемы с сетью
- `Invalid token` - неверный токен бота

### Типичные проблемы и решения

| Проблема | Решение |
|----------|---------|
| Бот не отвечает | `./botctl.sh restart` |
| Лаги в ответах | Проверьте нагрузку: `top` (CPU/память) |
| Ошибки в логах | Посмотрите полный лог: `tail -100 bot.log` |
| Supervisor не работает | Проверьте процессы: `ps aux \| grep python` |
| Данные не сохраняются | Проверьте права: `ls -la leads_backup/` |

---

## 🔄 Автоматический перезапуск

Supervisor (`supervisor.sh`) следит за ботом и автоматически перезапускает его при:
- Сбое Python процесса
- Ошибке в коде
- Проблемах с API

**Как это работает:**
1. Supervisor запускает бота
2. Следит за PID процесса
3. Если бот останавливается - ждет 5 секунд и запускает снова
4. Пишет в лог все события

**Проверить работу supervisor:**
```bash
ps aux | grep supervisor
# Должен быть запущен supervisor.sh
```

---

## 🛠 Обслуживание

### Еженедельно

- [ ] Проверить статус бота: `./botctl.sh status`
- [ ] Посмотреть последние логи: `tail -50 bot.log`
- [ ] Скачать CSV с лидами: `scp leads_backup/leads.csv ...`

### Ежемесячно

- [ ] Очистить старые логи: `truncate -s 0 bot.log` (осторожно!)
- [ ] Проверить размер файлов: `du -h leads_backup/`
- [ ] Создать бэкап лидов: `cp -r leads_backup leads_backup_$(date +%Y%m%d)`

### При проблемах

1. Проверьте статус: `./botctl.sh status`
2. Посмотрите логи: `tail -100 bot.log`
3. Попробуйте перезапуск: `./botctl.sh restart`
4. Проверьте интернет: `ping google.com`
5. Проверьте токены:
   ```bash
   python3 -c "from config import TELEGRAM_TOKEN, GEMINI_API_KEY; print('OK')"
   ```

---

## 📞 Настройка уведомлений

### Email уведомления при падении бота (опционально)

Создайте файл `monitor.sh`:

```bash
#!/bin/bash
cd /home/ubuntu/code_artifacts/archion_bot

if ! pgrep -f "python3.*bot.py" > /dev/null; then
    echo "⚠️ Бот не работает! $(date)" | mail -s "Архион бот упал" admin@example.com
    ./botctl.sh start
fi
```

Добавьте в cron (проверка каждые 5 минут):
```bash
*/5 * * * * /home/ubuntu/code_artifacts/archion_bot/monitor.sh
```

---

## 🔐 Безопасность

### Текущие токены

- **Telegram Bot Token:** хранится в `config.py`
- **Gemini API Key:** хранится в `config.py`
- **Google OAuth:** хранится в `/home/ubuntu/.config/abacusai_auth_secrets.json`

⚠️ **ВАЖНО:** Никогда не публикуйте эти файлы в Git или публичных местах!

### Ротация токенов

При необходимости смены токенов:

1. Замените токен в `config.py`:
   ```python
   TELEGRAM_TOKEN = "новый_токен"
   ```

2. Перезапустите бота:
   ```bash
   ./botctl.sh restart
   ```

---

## 📈 Метрики и аналитика

### Статистика использования

```bash
# Количество лидов всего
wc -l leads_backup/leads.csv

# Лиды за сегодня
grep "$(date +%Y-%m-%d)" leads_backup/leads.csv | wc -l

# Лиды с телефонами
grep -v "^,,,," leads_backup/leads.csv | wc -l

# Топ этапов воронки
cut -d',' -f23 leads_backup/leads.csv | sort | uniq -c | sort -nr
```

### Анализ диалогов

```bash
# Средняя длина диалога
grep "Прогресс для" bot.log | awk '{print $NF}' | sed 's/%//' | awk '{sum+=$1; n++} END {print sum/n "%"}'

# Популярные вопросы
grep "Сообщение от" bot.log | cut -d':' -f4- | sort | uniq -c | sort -nr | head -10
```

---

## 🎯 Дальнейшие улучшения

### Возможные доработки:

1. **Dashboard** - веб-интерфейс для просмотра лидов
2. **CRM интеграция** - автоматическая отправка лидов в AmoCRM/Битрикс24
3. **A/B тесты** - тестирование разных скриптов продаж
4. **Уведомления в Telegram** - отправка новых лидов менеджеру
5. **Голосовые сообщения** - распознавание и ответ на аудио

---

## 📚 Полезные ссылки

- **Документация Telegram Bot API:** https://core.telegram.org/bots/api
- **Gemini AI API:** https://ai.google.dev/docs
- **Python Telegram Bot:** https://python-telegram-bot.org/

---

## ❓ FAQ

**Q: Почему бот иногда медленно отвечает?**  
A: Gemini AI может иногда задерживать ответ на 2-5 секунд при высокой нагрузке. Это нормально.

**Q: Куда уходят лиды если Google Sheets не работает?**  
A: Все лиды всегда сохраняются локально в `leads_backup/` - это основной способ хранения.

**Q: Как удалить тестовые данные?**  
A: Откройте `leads_backup/leads.csv` и удалите ненужные строки. Или удалите весь файл: `rm leads_backup/leads.csv`

**Q: Бот забыл историю диалога после перезапуска?**  
A: Да, история хранится в памяти. После перезапуска пользователь должен написать `/start` заново.

**Q: Как изменить скрипт продаж?**  
A: Отредактируйте `SYSTEM_PROMPT` в файле `config.py`, затем перезапустите бота.

---

## 🚨 Экстренные контакты

**Техническая поддержка:**
- Telegram: @your_admin
- Email: admin@archion-stroy.ru

**Важные файлы для бэкапа:**
- `config.py` - токены и настройки
- `leads_backup/` - все лиды
- `bot.log` - логи работы

---

**Удачной работы! 🏡**
