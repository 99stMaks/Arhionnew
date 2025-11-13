
#!/bin/bash

# Скрипт перезапуска бота

echo "🔄 Перезапуск Архион строй бота..."

cd /home/ubuntu/code_artifacts/archion_bot

# Остановка
./stop_bot.sh

# Пауза
sleep 2

# Запуск
./start_bot.sh
