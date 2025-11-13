# 🚀 Быстрый старт - Архион строй бот

## ✅ Статус: ВСЁ РАБОТАЕТ!

Бот **запущен и работает прямо сейчас**! 🎉

---

## 🎮 Основные команды

```bash
cd /home/ubuntu/code_artifacts/archion_bot

# Проверить статус
./botctl.sh status

# Перезапустить бота
./botctl.sh restart

# Смотреть логи
./botctl.sh logs

# Остановить бота
./botctl.sh stop

# Запустить бота
./botctl.sh start
```

---

## 📊 Где смотреть лиды

### CSV файл (открывается в Excel):
```bash
cat leads_backup/leads.csv
```

### Полные данные (JSON):
```bash
cat leads_backup/leads.jsonl
```

### Google Sheets (если настроено):
https://docs.google.com/spreadsheets/d/1CfcerKqFJokGqhiaFfZthzpOsQBk9oOX_sgE18_1v9E/edit

---

## 🧪 Быстрый тест

1. Откройте Telegram
2. Найдите бота (или напишите по username)
3. Напишите `/start`
4. Бот должен ответить приветствием от Александра

**Ожидается:** Быстрый ответ (3-8 секунд)

---

## 📁 Важные файлы

| Файл | Описание |
|------|----------|
| `botctl.sh` | Управление ботом (start/stop/status) |
| `bot.log` | Логи работы |
| `leads_backup/leads.csv` | Лиды в CSV |
| `config.py` | Настройки и токены |
| `BOT_OPERATIONS_GUIDE.md` | Полная документация |

---

## 🔍 Проверка работы

```bash
# Бот работает?
./botctl.sh status
# Должно быть: ✅ Bot: Running

# Есть новые лиды?
tail -5 leads_backup/leads.csv

# Есть ошибки?
grep ERROR bot.log
# Должно быть: пусто или минимум ошибок
```

---

## ⚡ Что исправлено

✅ Бот не отвечал → Запущен supervisor с автоперезапуском  
✅ Останавливался при отключении ноутбука → Работает 24/7 в фоне  
✅ Google Sheets не работал → Данные сохраняются локально (CSV + JSONL)  
✅ Повторяющиеся приветствия → Исправлено в промптах AI  
✅ Повторяющиеся вопросы → Бот помнит контекст диалога  

---

## 📞 Нужна помощь?

Смотрите полную документацию:
- **BOT_OPERATIONS_GUIDE.md** - детальное руководство
- **TESTING_SUMMARY.md** - результаты тестирования
- **FIXES_SUMMARY.md** - история исправлений

---

**Всё готово! Бот работает! 🎉**
