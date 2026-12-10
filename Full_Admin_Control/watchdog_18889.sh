#!/data/data/com.termux/files/usr/bin/bash
FAC_DIR="/storage/emulated/0/Dev/Full_Admin_Control"
while true; do
  if ! curl -s -m 3 http://127.0.0.1:18889/ >/dev/null 2>&1; then
    echo "[$(date '+%F %T')] 18889 down -> restarting Full_Admin_Control"
    bash "$FAC_DIR/run_18889.sh"
  fi
  sleep 10
done
