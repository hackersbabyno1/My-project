#!/data/data/com.termux/files/usr/bin/bash
set -u
BOT_DIR="/storage/emulated/0/Dev/ai_girl_bot"
CLI_BOT="$BOT_DIR/girl_cli_bot.py"
BRO_LOG="/storage/emulated/0/Dev/logs/bro_bot.log"
RUN_LOG="/storage/emulated/0/Dev/logs/siblings_last.log"
VPS_HOST="root@162.35.47.89"
mkdir -p /storage/emulated/0/Dev/logs && cd "$BOT_DIR" || exit 1
{
  echo "=== [1] CLI ==="
  MY_PID="$$"
  PPID_1="$PPID"
  for p in $(pgrep -f "[p]ython3.*girl_cli_bot\.py" || true); do
    [ "$p" != "$MY_PID" ] && [ "$p" != "$PPID_1" ] && kill "$p" 2>/dev/null && echo "kill $p"
  done
  sleep 0.5
  EXTRA=$(pgrep -f "[p]ython3.*girl_cli_bot\.py" | tail -n +2 || true)
  for e in $EXTRA; do
    [ "$e" != "$MY_PID" ] && [ "$e" != "$PPID_1" ] && kill -9 "$e" 2>/dev/null && echo "kill -9 $e"
  done
  echo "=== [2] BRO + NONG ==="
  [ -f "$BOT_DIR/bot_core.py" ] && ! pgrep -f "[p]ython3.*bot_core\.py" >/dev/null 2>&1 && nohup python3 "$BOT_DIR/bot_core.py" >>"$BRO_LOG" 2>&1 </dev/null &
  echo "[บอท Android] ready"
  if ssh -n -o ConnectTimeout=5 -o BatchMode=yes -o StrictHostKeyChecking=no "$VPS_HOST" true 2>/dev/null; then
    ssh -n -o ConnectTimeout=6 -o BatchMode=yes "$VPS_HOST" "systemctl is-active Bot_DebiaN.service bot02-ws.service 2>/dev/null || true; ss -tulpn | awk '/:3000|:8080/' || true"
  else
    echo "[บอท Debian] no VPS - skip"
  fi
} >"$RUN_LOG" 2>&1
cat "$RUN_LOG"
if [ -t 0 ]; then
  echo ""
  echo "กด Enter เพื่อเข้า CLI..."
  read -r _
  python3 "$CLI_BOT"
fi
