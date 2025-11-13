#!/bin/bash
# Stop script for Archion Bot

echo "🛑 Stopping Archion Bot..."

# Kill the bot process
pkill -f "python3.*bot.py"

# Remove PID file
rm -f /home/ubuntu/code_artifacts/archion_bot/bot.pid

echo "✅ Bot stopped"
