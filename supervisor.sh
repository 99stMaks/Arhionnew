#!/bin/bash

# Supervisor script for Archion Bot
# Keeps the bot running and restarts it if it crashes

BOT_DIR="/home/ubuntu/code_artifacts/archion_bot"
PID_FILE="$BOT_DIR/bot.pid"
LOG_FILE="$BOT_DIR/bot.log"

cd "$BOT_DIR"

echo "🏡 Archion Bot Supervisor started at $(date)" | tee -a "$LOG_FILE"

while true; do
    # Check if bot is already running
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            echo "✅ Bot is already running (PID: $PID)"
            sleep 60
            continue
        else
            echo "⚠️ Stale PID file found, removing..."
            rm -f "$PID_FILE"
        fi
    fi
    
    # Start the bot
    echo "🚀 Starting bot at $(date)" | tee -a "$LOG_FILE"
    python3 "$BOT_DIR/bot.py" >> "$LOG_FILE" 2>&1 &
    BOT_PID=$!
    echo $BOT_PID > "$PID_FILE"
    
    echo "✅ Bot started with PID: $BOT_PID" | tee -a "$LOG_FILE"
    
    # Wait for the bot process
    wait $BOT_PID
    EXIT_CODE=$?
    
    echo "❌ Bot stopped with exit code $EXIT_CODE at $(date)" | tee -a "$LOG_FILE"
    rm -f "$PID_FILE"
    
    # Wait before restarting
    echo "⏳ Waiting 5 seconds before restart..." | tee -a "$LOG_FILE"
    sleep 5
done
