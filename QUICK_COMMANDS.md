# ⚡ Быстрые команды управления ботом "Архион строй"

## 🎯 Основные команды

### Статус бота
```bash
sudo supervisorctl status archion-bot
```

### Перезапуск бота
```bash
sudo supervisorctl restart archion-bot
```

### Остановка бота
```bash
sudo supervisorctl stop archion-bot
```

### Запуск бота
```bash
sudo supervisorctl start archion-bot
```

---

## 📊 Просмотр логов

### Логи в реальном времени
```bash
sudo tail -f /var/log/supervisor/archion-bot-error.log
```

### Последние 50 строк
```bash
sudo tail -50 /var/log/supervisor/archion-bot-error.log
```

---

## 🔍 Быстрая проверка

```bash
# Проверить всё сразу
echo "=== СТАТУС ===" && \
sudo supervisorctl status archion-bot && \
echo -e "\n=== ПРОЦЕСС ===" && \
ps aux | grep bot.py | grep -v grep && \
echo -e "\n=== ПОСЛЕДНИЕ ЛОГИ ===" && \
sudo tail -10 /var/log/supervisor/archion-bot-error.log
```

---

## 📁 Важные файлы

- **Конфигурация:** `/etc/supervisor/conf.d/archion-bot.conf`
- **Логи:** `/var/log/supervisor/archion-bot*.log`
- **Код бота:** `/home/ubuntu/code_artifacts/archion_bot/bot.py`
- **Данные клиентов:** `/home/ubuntu/code_artifacts/archion_bot/clients_data.csv`

---

## 🆘 При проблемах

1. Посмотрите логи:
   ```bash
   sudo tail -50 /var/log/supervisor/archion-bot-error.log
   ```

2. Перезапустите бота:
   ```bash
   sudo supervisorctl restart archion-bot
   ```

3. Если не помогло - см. полную документацию в `SERVICE_MANAGEMENT.md`

---

**💡 Совет:** После изменения кода всегда перезапускайте бота!
