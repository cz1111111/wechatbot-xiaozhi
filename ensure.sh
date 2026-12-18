#!/bin/bash
service cron start >/dev/null 2>&1 || true
cd /opt/guest-bot || exit 0
exec 9>/opt/guest-bot/ensure.lock
flock -n 9 || exit 0
if pgrep -f "daemon.py --llm" >/dev/null; then exit 0; fi
if ! grep -q "^LLM_API_KEY=." .env 2>/dev/null; then exit 0; fi
if [ ! -f data/session.json ]; then exit 0; fi
echo "$(date "+%Y-%m-%d %H:%M:%S") starting guest-bot" >> /opt/guest-bot/watchdog.log
tmux kill-session -t guest-bot 2>/dev/null
tmux new-session -d -s guest-bot "/opt/guest-bot/run.sh >> /opt/guest-bot/app.log 2>&1" 9>&-
