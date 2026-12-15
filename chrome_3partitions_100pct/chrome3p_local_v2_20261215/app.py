from datetime import datetime
import os
import subprocess
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

ADMIN_ROOT = "/storage/emulated/0/Dev"
TERMUX_ROOT = os.path.expanduser("~")
VPS_HOST = "root@162.35.47.89"


def safe_local_list(base_dir, rel_path=""):
    base_real = os.path.realpath(base_dir)
    target_real = os.path.realpath(os.path.join(base_real, rel_path))
    if target_real != base_real and not target_real.startswith(base_real + os.sep):
        return None, "Path outside allowed zone"
    if not os.path.exists(target_real):
        return None, "Path does not exist"
    if os.path.isfile(target_real):
        st_file = os.stat(target_real)
        return {"type": "file", "path": rel_path, "mtime": datetime.fromtimestamp(st_file.st_mtime).strftime("%Y-%m-%d %H:%M"), "size": st_file.st_size}, None

    items = []
    for name in sorted(os.listdir(target_real), key=lambda s: s.lower()):
        full = os.path.join(target_real, name)
        is_dir = os.path.isdir(full)
        size = 0
        if not is_dir:
            try:
                size = os.path.getsize(full)
            except OSError:
                size = 0
        try:
            st_item = os.stat(full)
            mtime_str = datetime.fromtimestamp(st_item.st_mtime).strftime("%Y-%m-%d %H:%M")
        except OSError:
            mtime_str = ""
        items.append({
            "name": name,
            "is_dir": is_dir,
            "mtime": mtime_str, "size": size,
            "rel": os.path.join(rel_path, name).strip("/"),
        })
    return {"type": "dir", "path": rel_path, "root": base_real, "items": items}, None


def read_local_file(base_dir, rel_path):
    base_real = os.path.realpath(base_dir)
    target_real = os.path.realpath(os.path.join(base_real, rel_path))
    if not target_real.startswith(base_real + os.sep) or not os.path.isfile(target_real):
        return None, "Invalid file"
    if os.path.getsize(target_real) > 200_000:
        return None, "File larger than 200KB"
    try:
        with open(target_real, "r", encoding="utf-8", errors="replace") as f:
            return f.read(), None
    except OSError as e:
        return None, str(e)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/admin")
def api_admin():
    rel = request.args.get("path", "")
    file_rel = request.args.get("file", "")
    if file_rel:
        content, err = read_local_file(ADMIN_ROOT, file_rel)
        return jsonify({"ok": err is None, "content": content, "error": err})
    data, err = safe_local_list(ADMIN_ROOT, rel)
    return jsonify({"ok": err is None, "data": data, "error": err})


@app.route("/api/termux")
def api_termux():
    rel = request.args.get("path", "")
    file_rel = request.args.get("file", "")
    if file_rel:
        content, err = read_local_file(TERMUX_ROOT, file_rel)
        return jsonify({"ok": err is None, "content": content, "error": err})
    data, err = safe_local_list(TERMUX_ROOT, rel)
    return jsonify({"ok": err is None, "data": data, "error": err})



def _run_vps_ssh(remote_cmd, timeout=7):
    import shutil
    vps_pass = 'Admin@#$&!?1'
    if shutil.which("sshpass"):
        cmd = [
            "sshpass", "-p", vps_pass,
            "ssh", "-o", "StrictHostKeyChecking=no",
            "-o", "UserKnownHostsFile=/dev/null",
            "-o", "ConnectTimeout=4",
            VPS_HOST, remote_cmd
        ]
    else:
        cmd = [
            "ssh", "-o", "StrictHostKeyChecking=no",
            "-o", "UserKnownHostsFile=/dev/null",
            "-o", "ConnectTimeout=4",
            "-o", "BatchMode=yes",
            VPS_HOST, remote_cmd
        ]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)

@app.route("/api/vps")
def api_vps():
    import urllib.request
    import urllib.parse
    import shutil

    vps_ip = "162.35.47.89"
    vps_port = "18888"
    vps_pass = 'Admin@#$&!?1'
    has_sshpass = shutil.which("sshpass") is not None

    def run_vps_cmd(remote_cmd):
        if has_sshpass:
            base = ["sshpass", "-p", vps_pass, "ssh", "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null", "-o", "ConnectTimeout=4", VPS_HOST, remote_cmd]
        else:
            base = ["ssh", "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null", "-o", "ConnectTimeout=4", "-o", "BatchMode=yes", VPS_HOST, remote_cmd]
        return subprocess.run(base, capture_output=True, text=True, timeout=7)

    file_target = request.args.get("file", "")
    if file_target:
        if not file_target.startswith("/"):
            file_target = "/root/" + file_target
        if any(ch in file_target for ch in [";", "&", "|", "`", chr(36), "(", ")", "\n", "\r"]):
            return jsonify({"ok": False, "error": "Invalid file path"})
        try:
            r = run_vps_cmd(f"head -c 204800 -- {file_target} 2>&1")
            if r.returncode == 0:
                return jsonify({"ok": True, "content": r.stdout, "error": None})
        except Exception:
            pass
        try:
            rel_q = urllib.parse.quote(file_target.lstrip("/"))
            with urllib.request.urlopen(f"http://{vps_ip}:{vps_port}/{rel_q}", timeout=4) as resp:
                data_bytes = resp.read(204800)
                return jsonify({"ok": True, "content": data_bytes.decode("utf-8", errors="replace"), "error": None})
        except Exception as e:
            return jsonify({"ok": False, "content": "", "error": f"SSH & VPS:18888 failed: {e}"})

    target = request.args.get("path", "/root")
    if not target.startswith("/"):
        target = "/root/" + target
    if any(ch in target for ch in [";", "&", "|", "`", "$", "(", ")", "\n", "\r"]):
        return jsonify({"ok": False, "error": "Invalid path characters"})

    try:
        res = run_vps_cmd(f"ls -la --group-directories-first {target} 2>&1 || true")
        lines = [ln for ln in res.stdout.splitlines() if ln.strip() and not ln.startswith("total ")]
        items = []
        for ln in lines:
            parts = ln.split(None, 8)
            if len(parts) < 9:
                continue
            perms, _, _, _, size_str, mon, day, time_or_yr, name = parts
            if name in (".", ".."):
                continue
            is_dir = perms.startswith("d") or perms.startswith("l")
            try:
                size_val = int(size_str)
            except ValueError:
                size_val = 0
            clean_name = name.split(" -> ")[0]
            items.append({
                "name": name,
                "clean_name": clean_name,
                "is_dir": is_dir,
                "mtime": f"{mon} {day} {time_or_yr}".strip(),
                "size": size_val,
                "meta": f"{mon} {day} {time_or_yr}",
                "full_path": os.path.join(target, clean_name),
            })
        if items or res.returncode == 0:
            return jsonify({
                "ok": True,
                "data": {"root": VPS_HOST, "path": target, "items": items, "raw": res.stdout},
            })
    except subprocess.TimeoutExpired:
        pass
    except Exception:
        pass

    # สำรองผ่านพอร์ต 18888 บน VPS หาก SSH ยังไม่ติดหรือหมดเวลา
    try:
        rel_dir = target.lstrip("/")
        url = f"http://{vps_ip}:{vps_port}/" + (urllib.parse.quote(rel_dir) + "/" if rel_dir else "")
        with urllib.request.urlopen(url, timeout=4) as resp:
            html_txt = resp.read(262144).decode("utf-8", errors="replace")
        import re
        names = re.findall(r'href="([^"#?]+)"', html_txt)
        items = []
        for nm in names:
            if nm in ("../", "/") or nm.startswith("http"):
                continue
            clean = urllib.parse.unquote(nm).rstrip("/")
            if not clean:
                continue
            is_dir = nm.endswith("/")
            items.append({
                "name": clean,
                "clean_name": clean,
                "is_dir": is_dir,
                "mtime": "18888",
                "size": 0,
                "meta": "VPS:18888",
                "full_path": os.path.join(target, clean),
            })
        return jsonify({
            "ok": True,
            "data": {"root": f"{vps_ip}:{vps_port}", "path": target, "items": items, "raw": html_txt[:2000]},
        })
    except Exception as e:
        return jsonify({"ok": False, "error": f"SSH timeout/error & VPS:18888 unreachable: {e}"})

@app.route("/api/procs")
def api_procs():
    def clean_ps(lines):
        out = []
        skip_exact_or_sub = (
            "/sbin/init", "(sd-pam)", "sshd: /usr/sbin/sshd -D",
            "agetty", "dhclient", "chronyd", "dbus-daemon",
            "unattended-upgrade", "/usr/lib/systemd/", "/lib/systemd/",
            "multiprocessing.resource_tracker"
        )
        for ln in lines:
            s = ln.strip()
            if not s or s.startswith(("UID ", "USER ")):
                continue
            parts = s.split(None, 7)
            pid = parts[1] if len(parts) >= 2 else ""
            cmd = parts[7] if len(parts) >= 8 else s
            if pid in ("0", "1", "2"):
                continue
            if cmd.startswith("[") and cmd.endswith("]"):
                continue
            if "ps -ef" in cmd or "ps aux" in cmd:
                continue
            if any(w in cmd for w in skip_exact_or_sub):
                continue
            out.append(s)
        return out
    termux_procs = []
    vps_procs = []
    try:
        r1 = subprocess.run(["ps", "-ef"], capture_output=True, text=True, timeout=5)
        out1 = r1.stdout if r1.stdout else subprocess.run(["ps", "aux"], capture_output=True, text=True, timeout=5).stdout
        termux_procs = clean_ps(out1.splitlines())
    except Exception as e:
        termux_procs = [f"error: {e}"]
    try:
        r2 = _run_vps_ssh("ps -ef", timeout=8)
        if r2.returncode == 0:
            vps_procs = clean_ps(r2.stdout.splitlines())
        else:
            vps_procs = [f"SSH error: {(r2.stderr or r2.stdout).strip()}"]
    except subprocess.TimeoutExpired:
        vps_procs = ["SSH timeout"]
    except Exception as e:
        vps_procs = [f"error: {e}"]
    return jsonify({"ok": True, "data": {"termux": termux_procs, "vps": vps_procs}})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=18888, debug=True)
