# -*- coding: utf-8 -*-
import subprocess
import os
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

# กำหนดพาร์ทตามที่ป๋าต้องการ
TERMUX_HOME = os.path.expanduser("~")  # พาร์ท Home ของ Termux (/data/data/com.termux/files/home)
ADMIN_EXTERNAL_DIR = "/storage/emulated/0/Dev/ai_workspace_ch3"  # พาร์ทพื้นที่จัดเก็บภายนอกของแอดมิน

terminal_state = {
    "last_cmd": "",
    "last_output": "Termux Terminal Ready...",
    "history": []
}

@app.route("/")
def index():
    return render_template("index.html")

# 1. AI-to-AI Bridge
@app.route("/api/bridge", methods=["POST"])
def api_bridge():
    data = request.get_json() or {}
    prompt = data.get("prompt", "")
    return jsonify({"status": "success", "result": f"Family AI ตอบกลับ: ได้รับข้อความ '{prompt}' เรียบร้อย"})

# 2. Direct AI Control
@app.route("/api/control", methods=["POST"])
def api_control():
    data = request.get_json() or {}
    prompt = data.get("prompt", "")
    return jsonify({"status": "success", "result": f"AI Control ประมวลผลสำเร็จ: {prompt}"})

# 3. Workspace / Agent
@app.route("/api/workspace", methods=["POST"])
def api_workspace():
    data = request.get_json() or {}
    prompt = data.get("prompt", "")
    return jsonify({"status": "success", "result": f"Workspace Agent ทำงานสำเร็จสำหรับ: {prompt}"})

# 4. Termux Shell (Real-time 2-Way)
@app.route("/api/shell", methods=["POST"])
def api_shell():
    global terminal_state
    data = request.get_json() or {}
    cmd = data.get("cmd", "")
    if not cmd:
        return jsonify({"status": "error", "result": "ไม่ได้ระบุคำสั่ง"})
    try:
        process = subprocess.run(
            cmd, shell=True, capture_output=True, text=True,
            cwd=ADMIN_EXTERNAL_DIR if os.path.exists(ADMIN_EXTERNAL_DIR) else os.getcwd(),
            timeout=10
        )
        output = process.stdout if process.returncode == 0 else (process.stderr or process.stdout)
        result_text = output.strip() or "รันสำเร็จ (ไม่มีข้อความตอบกลับ)"
        
        terminal_state["last_cmd"] = cmd
        terminal_state["last_output"] = f"$ {cmd}\n{result_text}"
        terminal_state["history"].append(terminal_state["last_output"])
        
        return jsonify({"status": "success", "result": terminal_state["last_output"]})
    except Exception as e:
        return jsonify({"status": "error", "result": f"เกิดข้อผิดพลาด: {str(e)}"})

@app.route("/api/shell-status", methods=["GET"])
def api_shell_status():
    global terminal_state
    return jsonify(terminal_state)

# 5. Termux Home Directory Files (พาร์ท Home ของ Termux)
@app.route("/api/home-files", methods=["GET"])
def api_home_files():
    try:
        target_dir = TERMUX_HOME if os.path.exists(TERMUX_HOME) else "/data/data/com.termux/files/home"
        result = subprocess.run(f"ls -la '{target_dir}'", shell=True, capture_output=True, text=True)
        files_output = result.stdout if result.returncode == 0 else result.stderr
        return jsonify({"status": "success", "result": f"📂 Termux Home Path: {target_dir}\n\n{files_output}"})
    except Exception as e:
        return jsonify({"status": "error", "result": str(e)})

# 6. Option 6 System / Admin External Storage (พื้นที่จัดเก็บภายนอกของแอดมิน)
@app.route("/api/option6", methods=["POST"])
def api_option6():
    try:
        target_dir = ADMIN_EXTERNAL_DIR if os.path.exists(ADMIN_EXTERNAL_DIR) else "/storage/emulated/0"
        result = subprocess.run(f"ls -la '{target_dir}'", shell=True, capture_output=True, text=True)
        files_output = result.stdout if result.returncode == 0 else result.stderr
        return jsonify({"status": "success", "result": f"🗂️ Admin External Storage: {target_dir}\n\n{files_output}"})
    except Exception as e:
        return jsonify({"status": "error", "result": str(e)})

# 7-10. Standby / รอโปรเจกต์มาเสียบ
@app.route("/api/option7", methods=["POST"])
def api_option7():
    return jsonify({"status": "success", "result": "🟡 [ฟังก์ชันที่ 7] สถานะ: พร้อมทำงาน (Standby) - รอโปรเจกต์มาเสียบ"})

@app.route("/api/option8", methods=["POST"])
def api_option8():
    return jsonify({"status": "success", "result": "🟡 [ฟังก์ชันที่ 8] สถานะ: พร้อมทำงาน (Standby) - รอโปรเจกต์มาเสียบ"})

@app.route("/api/option9", methods=["POST"])
def api_option9():
    return jsonify({"status": "success", "result": "🟡 [ฟังก์ชันที่ 9] สถานะ: พร้อมทำงาน (Standby) - รอโปรเจกต์มาเสียบ"})

@app.route("/api/option10", methods=["POST"])
@app.route("/api/future", methods=["POST"])
def api_option10():
    return jsonify({"status": "success", "result": "🟡 [ฟังก์ชันที่ 10] สถานะ: พร้อมทำงาน (Standby) - รอโปรเจกต์มาเสียบ"})


@app.route("/api/vision_index")
def api_vision_index():
    import json
    p = "/storage/emulated/0/Dev/ai_workspace_ch3/vision_batch_index.json"
    d = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []
    return jsonify({"total_images": len(d), "total_size_mb": round(sum(x.get("size_bytes",0) for x in d)/1048576, 2), "items": d})

@app.route("/api/vision_img")
def api_vision_img():
    from flask import send_file
    p = request.args.get("path", "")
    return send_file(p) if p and os.path.isfile(p) else ("Not Found", 404)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=18888, debug=True, use_reloader=False)
