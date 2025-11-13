
#!/bin/bash

# Скрипт проверки статуса бота

echo "🔍 Проверка статуса Архион строй бота..."

cd /home/ubuntu/code_artifacts/archion_bot

if [ -f bot.pid ]; then
    PID=$(cat bot.pid)
    if ps -p $PID > /dev/null; then
        echo "✅ Бот работает (PID: $PID)"
        echo ""
        echo "📊 Информация о процессе:"
        ps -p $PID -o pid,cmd,%cpu,%mem,etime
        echo ""
        echo "📝 Последние 10 строк логов:"
        tail -n 10 bot.log
    else
        echo "❌ Бот не работает (устаревший PID файл)"
        rm bot.pid
    fi
else
    PID=$(pgrep -f "python bot.py")
    if [ ! -z "$PID" ]; then
        echo "⚠️  Бот работает, но PID файл отсутствует"
        echo "   PID: $PID"
        echo $PID > bot.pid
    else
        echo "❌ Бот не запущен"
        echo "   Запустите бота: ./start_bot.sh"
    fi
fi
