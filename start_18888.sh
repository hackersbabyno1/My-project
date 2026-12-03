#!/data/data/com.termux/files/usr/bin/bash
export LOCKED_PORT=18888 PORT=18888 VPS_BRIDGE_URL="http://162.35.47.89:18888"
pkill -f "termux_fs_65535.py" 2>/dev/null || true
pkill -f "18890:127.0.0.1:" 2>/dev/null || true
pkill -f "18888:127.0.0.1:" 2>/dev/null || true
pkill -f "termux_18888_unified.py" 2>/dev/null || true

ssh -n -o ConnectTimeout=8 root@162.35.47.89 'pkill -f "vps_bridge.py" 2>/dev/null || true; sed -i "s/^#*GatewayPorts.*/GatewayPorts yes/" /etc/ssh/sshd_config; grep -q "^GatewayPorts yes" /etc/ssh/sshd_config || echo "GatewayPorts yes" >> /etc/ssh/sshd_config; systemctl restart ssh 2>/dev/null || service ssh restart 2>/dev/null || true'

nohup python3 "$HOME/termux_18888_unified.py" </dev/null >"$HOME/termux_18888.log" 2>&1 &
sleep 1
ssh -N -f -o ExitOnForwardFailure=yes -o ConnectTimeout=8 -o ServerAliveInterval=30 -R 0.0.0.0:18888:127.0.0.1:18888 root@162.35.47.89
curl -s -m 6 "http://162.35.47.89:18888/api/vps?source=termux&path=/data/data/com.termux/files/home" | head -c 250; echo ""
