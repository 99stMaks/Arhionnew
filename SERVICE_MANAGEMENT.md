# 🤖 Управление сервисом Telegram бота "Архион строй"

## 📋 Оглавление
1. [Информация о сервисе](#информация-о-сервисе)
2. [Команды управления](#команды-управления)
3. [Просмотр логов](#просмотр-логов)
4. [Решение проблем](#решение-проблем)
5. [Дополнительная информация](#дополнительная-информация)

---

## ℹ️ Информация о сервисе

**Система управления процессами:** Supervisor  
**Название сервиса:** `archion-bot`  
**Рабочая директория:** `/home/ubuntu/code_artifacts/archion_bot`  
**Главный файл:** `bot.py`  
**Виртуальное окружение:** `/home/ubuntu/code_artifacts/archion_bot/venv`

### Конфигурация сервиса
- **Конфигурационный файл:** `/etc/supervisor/conf.d/archion-bot.conf`
- **Автозапуск:** Включен (autostart=true)
- **Автоперезапуск:** Включен (autorestart=true)
- **Задержка перед перезапуском:** 10 секунд
- **Максимум попыток перезапуска:** 3

---

## 🎮 Команды управления

### Проверка статуса сервиса
```bash
sudo supervisorctl status archion-bot
```
**Результат:** Показывает текущее состояние бота (RUNNING/STOPPED), PID процесса и время работы

### Запуск бота
```bash
sudo supervisorctl start archion-bot
```
**Описание:** Запускает бота вручную (если он остановлен)

### Остановка бота
```bash
sudo supervisorctl stop archion-bot
```
**Описание:** Останавливает работу бота

### Перезапуск бота
```bash
sudo supervisorctl restart archion-bot
```
**Описание:** Перезапускает бота (полезно после изменений в коде)

### Обновление конфигурации
```bash
sudo supervisorctl reread
sudo supervisorctl update
```
**Описание:** Перечитывает конфигурацию и применяет изменения (после редактирования `.conf` файла)

### Просмотр всех процессов supervisor
```bash
sudo supervisorctl status
```
**Описание:** Показывает статус всех управляемых процессов

### Управление supervisor
```bash
# Перезапуск supervisor
sudo supervisorctl reload

# Остановка supervisor и всех процессов
sudo supervisorctl shutdown
```

---

## 📊 Просмотр логов

### Основной лог бота (stdout)
```bash
sudo tail -f /var/log/supervisor/archion-bot.log
```
**Описание:** Просмотр логов в реальном времени

### Лог ошибок бота (stderr)
```bash
sudo tail -f /var/log/supervisor/archion-bot-error.log
```
**Описание:** Просмотр ошибок и предупреждений в реальном времени

### Просмотр последних N строк
```bash
# Последние 50 строк основного лога
sudo tail -50 /var/log/supervisor/archion-bot.log

# Последние 50 строк лога ошибок
sudo tail -50 /var/log/supervisor/archion-bot-error.log
```

### Поиск в логах
```bash
# Поиск ошибок
sudo grep "ERROR" /var/log/supervisor/archion-bot-error.log

# Поиск по дате
sudo grep "2025-10-27" /var/log/supervisor/archion-bot-error.log

# Поиск конкретной информации
sudo grep "Запуск" /var/log/supervisor/archion-bot-error.log
```

### Очистка логов (если они стали слишком большими)
```bash
sudo truncate -s 0 /var/log/supervisor/archion-bot.log
sudo truncate -s 0 /var/log/supervisor/archion-bot-error.log
```

---

## 🔧 Решение проблем

### Бот не запускается

1. **Проверьте статус:**
   ```bash
   sudo supervisorctl status archion-bot
   ```

2. **Проверьте логи ошибок:**
   ```bash
   sudo tail -50 /var/log/supervisor/archion-bot-error.log
   ```

3. **Проверьте конфигурацию:**
   ```bash
   cat /etc/supervisor/conf.d/archion-bot.conf
   ```

4. **Попробуйте перезапустить:**
   ```bash
   sudo supervisorctl restart archion-bot
   ```

### Бот падает после запуска

1. **Увеличьте время ожидания запуска** (в `/etc/supervisor/conf.d/archion-bot.conf`):
   ```ini
   startsecs=20
   ```

2. **Перечитайте конфигурацию:**
   ```bash
   sudo supervisorctl reread
   sudo supervisorctl update
   ```

### Бот не реагирует на команды

1. **Проверьте, работает ли процесс:**
   ```bash
   ps aux | grep bot.py
   ```

2. **Проверьте логи на наличие ошибок:**
   ```bash
   sudo tail -100 /var/log/supervisor/archion-bot-error.log
   ```

3. **Перезапустите бота:**
   ```bash
   sudo supervisorctl restart archion-bot
   ```

### Изменения в коде не применяются

После изменения кода **всегда перезапускайте бота:**
```bash
sudo supervisorctl restart archion-bot
```

### Supervisor не запускается

1. **Проверьте, запущен ли supervisord:**
   ```bash
   ps aux | grep supervisord
   ```

2. **Запустите supervisord вручную:**
   ```bash
   sudo supervisord -c /etc/supervisor/supervisord.conf
   ```

3. **Проверьте главный конфигурационный файл:**
   ```bash
   sudo supervisorctl -c /etc/supervisor/supervisord.conf
   ```

---

## 📚 Дополнительная информация

### Ручной запуск бота (для тестирования)

Если нужно запустить бота вручную для отладки:

1. **Остановите сервис:**
   ```bash
   sudo supervisorctl stop archion-bot
   ```

2. **Запустите бота вручную:**
   ```bash
   cd /home/ubuntu/code_artifacts/archion_bot
   source venv/bin/activate
   python3 bot.py
   ```

3. **После тестирования запустите сервис обратно:**
   ```bash
   sudo supervisorctl start archion-bot
   ```

### Проверка зависимостей

```bash
cd /home/ubuntu/code_artifacts/archion_bot
source venv/bin/activate
pip list
```

### Обновление зависимостей

```bash
cd /home/ubuntu/code_artifacts/archion_bot
source venv/bin/activate
pip install -r requirements.txt --upgrade
sudo supervisorctl restart archion-bot
```

### Мониторинг ресурсов

```bash
# Использование CPU и памяти ботом
ps aux | grep bot.py

# Детальная информация
top -p $(pgrep -f "bot.py")
```

### Автоматическая ротация логов

Создайте файл `/etc/logrotate.d/archion-bot`:

```bash
sudo nano /etc/logrotate.d/archion-bot
```

Добавьте:
```
/var/log/supervisor/archion-bot*.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
    create 0644 ubuntu ubuntu
    postrotate
        supervisorctl signal HUP archion-bot
    endscript
}
```

### Backup конфигурации

```bash
# Создать резервную копию конфигурации
sudo cp /etc/supervisor/conf.d/archion-bot.conf /etc/supervisor/conf.d/archion-bot.conf.backup

# Создать резервную копию данных бота
cp /home/ubuntu/code_artifacts/archion_bot/clients_data.csv ~/backups/clients_data_$(date +%Y%m%d).csv
```

---

## ✅ Быстрая справка по командам

| Действие | Команда |
|----------|---------|
| Статус | `sudo supervisorctl status archion-bot` |
| Запуск | `sudo supervisorctl start archion-bot` |
| Остановка | `sudo supervisorctl stop archion-bot` |
| Перезапуск | `sudo supervisorctl restart archion-bot` |
| Логи (real-time) | `sudo tail -f /var/log/supervisor/archion-bot-error.log` |
| Последние ошибки | `sudo tail -50 /var/log/supervisor/archion-bot-error.log` |

---

## 🎯 Проверка работы бота прямо сейчас

Выполните эти команды для быстрой проверки:

```bash
# 1. Проверить статус
sudo supervisorctl status archion-bot

# 2. Проверить, что процесс работает
ps aux | grep bot.py | grep -v grep

# 3. Посмотреть последние логи
sudo tail -20 /var/log/supervisor/archion-bot-error.log
```

Если всё в порядке, вы должны увидеть:
- Статус: `RUNNING`
- Процесс Python работает
- В логах нет критических ошибок

---

**Дата создания:** 27 октября 2025  
**Версия документа:** 1.0  
**Автор:** DeepAgent AI Assistant
