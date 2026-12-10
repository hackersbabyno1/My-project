app_file = "/storage/emulated/0/Dev/ai_workspace_ch3/app.py"
with open(app_file, "r", encoding="utf-8") as f:
    code = f.read()

# แทนที่ทีละ Route อย่างแม่นยำ
# 1. api_bridge
code = code.replace(
    '''@app.route("/api/bridge", methods=["POST"])
def api_bridge():
    data = request.get_json() or {}
    prompt = data.get("prompt", "")
    return jsonify({"status": "success", "result": f"Family AI ตอบกลับ: ได้รับข้อความ '{prompt}' เรียบร้อย"})''',
    '''@app.route("/api/bridge", methods=["POST"])
def api_bridge():
    data = request.get_json() or {}
    prompt = data.get("prompt", "")
    print(f"\\n🤖 [AI BRIDGE INCOMING]: {prompt}")
    res = f"Family AI ประมวลผลสำเร็จ: {prompt}"
    print(f"💻 [AI BRIDGE OUTPUT]: {res}")
    return jsonify({"status": "success", "result": res})'''
)

# 2. api_control
code = code.replace(
    '''@app.route("/api/control", methods=["POST"])
def api_control():
    data = request.get_json() or {}
    prompt = data.get("prompt", "")
    return jsonify({"status": "success", "result": f"AI Control ประมวลผลสำเร็จ: {prompt}"})''',
    '''@app.route("/api/control", methods=["POST"])
def api_control():
    data = request.get_json() or {}
    prompt = data.get("prompt", "")
    print(f"\\n⚡ [AI CONTROL INCOMING]: {prompt}")
    res = f"AI Control รันคำสั่งสำเร็จ: {prompt}"
    print(f"💻 [AI CONTROL OUTPUT]: {res}")
    return jsonify({"status": "success", "result": res})'''
)

# 3. api_workspace
code = code.replace(
    '''@app.route("/api/workspace", methods=["POST"])
def api_workspace():
    data = request.get_json() or {}
    prompt = data.get("prompt", "")
    return jsonify({"status": "success", "result": f"Workspace Agent ทำงานสำเร็จสำหรับ: {prompt}"})''',
    '''@app.route("/api/workspace", methods=["POST"])
def api_workspace():
    data = request.get_json() or {}
    prompt = data.get("prompt", "")
    print(f"\\n📁 [WORKSPACE AGENT INCOMING]: {prompt}")
    res = f"Workspace Agent จัดการสำเร็จสำหรับ: {prompt}"
    print(f"💻 [WORKSPACE AGENT OUTPUT]: {res}")
    return jsonify({"status": "success", "result": res})'''
)

with open(app_file, "w", encoding="utf-8") as f:
    f.write(code)

print("✅ อัปเดต API ทั้งหมด 1, 2, 3 ให้พ่น Log เรียบร้อยแล้ว!")
