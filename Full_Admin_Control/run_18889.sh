#!/data/data/com.termux/files/usr/bin/bash
cd /storage/emulated/0/Dev/Full_Admin_Control || exit 1
for pid in $(ps -ef 2>/dev/null | awk '$2 != "'"$$"'" && /importlib\.util.*18889/ {print $2}'); do
  kill "$pid" 2>/dev/null || true
done
nohup python3 -c "import importlib.util, sys; sys.path.insert(0, '.'); spec = importlib.util.spec_from_file_location('fac_app', 'app.py'); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); mod.app.run(host='0.0.0.0', port=18889, debug=False, use_reloader=False)" > ~/full_admin_control_18889.log 2>&1 &
sleep 2
curl -s -o /dev/null -w "Full_Admin_Control (18889) -> HTTP %{http_code}\n" http://127.0.0.1:18889/
