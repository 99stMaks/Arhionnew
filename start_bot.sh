#!/bin/bash

echo "🏡 Запуск бота Архион строй..."
echo ""

# Проверка зависимостей
if ! python3 -c "import telegram" 2>/dev/null; then
    echo "📦 Установка зависимостей..."
    pip install -r requirements.txt
    echo ""
fi

# Запуск бота
echo "🚀 Бот запускается..."
echo "✅ Нажмите Ctrl+C для остановки"
echo ""

python3 bot.py
