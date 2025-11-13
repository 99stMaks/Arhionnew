#!/bin/bash

# Bot Control Script
# Usage: ./botctl.sh {start|stop|restart|status|logs}

BOT_DIR="/home/ubuntu/code_artifacts/archion_bot"
PID_FILE="$BOT_DIR/bot.pid"
SUPERVISOR_PID_FILE="$BOT_DIR/supervisor.pid"
LOG_FILE="$BOT_DIR/bot.log"

cd "$BOT_DIR"

get_bot_pid() {
    if [ -f "$PID_FILE" ]; then
        cat "$PID_FILE"
    fi
}

get_supervisor_pid() {
    if [ -f "$SUPERVISOR_PID_FILE" ]; then
        cat "$SUPERVISOR_PID_FILE"
    fi
}

is_running() {
    local pid=$(get_bot_pid)
    if [ -n "$pid" ] && ps -p "$pid" > /dev/null 2>&1; then
        return 0
    fi
    return 1
}

is_supervisor_running() {
    local pid=$(get_supervisor_pid)
    if [ -n "$pid" ] && ps -p "$pid" > /dev/null 2>&1; then
        return 0
    fi
    return 1
}

start_bot() {
    if is_supervisor_running; then
        echo "✅ Bot supervisor is already running (PID: $(get_supervisor_pid))"
        if is_running; then
            echo "✅ Bot is running (PID: $(get_bot_pid))"
        else
            echo "⏳ Bot is starting..."
        fi
        return 0
    fi
    
    echo "🚀 Starting bot supervisor..."
    chmod +x "$BOT_DIR/supervisor.sh"
    nohup "$BOT_DIR/supervisor.sh" > /dev/null 2>&1 &
    echo $! > "$SUPERVISOR_PID_FILE"
    
    echo "✅ Supervisor started (PID: $(get_supervisor_pid))"
    echo "⏳ Waiting for bot to start..."
    sleep 3
    
    if is_running; then
        echo "✅ Bot is running (PID: $(get_bot_pid))"
    else
        echo "⚠️ Bot is starting... Check logs: tail -f $LOG_FILE"
    fi
}

stop_bot() {
    echo "🛑 Stopping bot..."
    
    # Stop supervisor first
    if is_supervisor_running; then
        local spid=$(get_supervisor_pid)
        echo "Stopping supervisor (PID: $spid)..."
        kill "$spid" 2>/dev/null
        rm -f "$SUPERVISOR_PID_FILE"
    fi
    
    # Stop bot
    if is_running; then
        local pid=$(get_bot_pid)
        echo "Stopping bot (PID: $pid)..."
        kill "$pid" 2>/dev/null
        sleep 2
        
        # Force kill if still running
        if ps -p "$pid" > /dev/null 2>&1; then
            kill -9 "$pid" 2>/dev/null
        fi
        
        rm -f "$PID_FILE"
    fi
    
    echo "✅ Bot stopped"
}

status_bot() {
    echo "=== Archion Bot Status ==="
    echo ""
    
    if is_supervisor_running; then
        echo "✅ Supervisor: Running (PID: $(get_supervisor_pid))"
    else
        echo "❌ Supervisor: Not running"
    fi
    
    if is_running; then
        local pid=$(get_bot_pid)
        echo "✅ Bot: Running (PID: $pid)"
        echo ""
        echo "Process info:"
        ps -p "$pid" -o pid,ppid,etime,cmd
    else
        echo "❌ Bot: Not running"
    fi
    
    echo ""
    echo "Log file: $LOG_FILE"
    echo "Last 5 lines:"
    tail -n 5 "$LOG_FILE" 2>/dev/null || echo "(no logs yet)"
}

show_logs() {
    if [ -f "$LOG_FILE" ]; then
        tail -f "$LOG_FILE"
    else
        echo "No log file found at $LOG_FILE"
    fi
}

case "$1" in
    start)
        start_bot
        ;;
    stop)
        stop_bot
        ;;
    restart)
        stop_bot
        sleep 2
        start_bot
        ;;
    status)
        status_bot
        ;;
    logs)
        show_logs
        ;;
    *)
        echo "Usage: $0 {start|stop|restart|status|logs}"
        echo ""
        echo "Commands:"
        echo "  start   - Start the bot"
        echo "  stop    - Stop the bot"
        echo "  restart - Restart the bot"
        echo "  status  - Show bot status"
        echo "  logs    - Show and follow bot logs"
        exit 1
        ;;
esac
