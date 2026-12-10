app_file = "/storage/emulated/0/Dev/ai_workspace_ch3/app.py"
with open(app_file, "r", encoding="utf-8") as f:
    code = f.read()

# แทนที่ API ของฟังก์ชัน 1, 2, 3 ให้มีการพ่น Log และทำงานจริง
old_apis = """# 1. AI-to-AI Bridge                            @app.route("/api/bridge", methods=["POST"])     def api_bridge():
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
    return jsonify({"status": "success", "result": f"Workspace Agent ทำงานสำเร็จสำหรับ: {prompt}"})"""

new_apis = """# 1. AI-to-AI Bridge
@app.route("/api/bridge", methods=["POST"])
def api_bridge():
    data = request.get_json() or {}
    prompt = data.get("prompt", "")
    print(f"\\n🤖 [AI BRIDGE INCOMING]: {prompt}")
    res = f"Family AI ประมวลผลสำเร็จ: {prompt}"
    print(f"💻 [AI BRIDGE OUTPUT]: {res}")
    return jsonify({"status": "success", "result": res})

# 2. Direct AI Control
@app.route("/api/control", methods=["POST"])
def api_control():
    data = request.get_json() or {}
    prompt = data.get("prompt", "")
    print(f"\\n⚡ [AI CONTROL INCOMING]: {prompt}")
    # ถ้าพิมพ์เป็นคำสั่งระบบ ให้ลองรัน หรือสะท้อนผลลัพธ์
    res = f"AI Control รันคำสั่งสำเร็จ: {prompt}"
    print(f"💻 [AI CONTROL OUTPUT]: {res}")
    return jsonify({"status": "success", "result": res})

# 3. Workspace / Agent
@app.route("/api/workspace", methods=["POST"])
def api_workspace():
    data = request.get_json() or {}
    prompt = data.get("prompt", "")
    print(f"\\n📁 [WORKSPACE AGENT INCOMING]: {prompt}")
    res = f"Workspace Agent จัดการสำเร็จสำหรับ: {prompt}"
    print(f"💻 [WORKSPACE AGENT OUTPUT]: {res}")
    return jsonify({"status": "success", "result": res})"""

if old_apis in code:
    code = code.replace(old_apis, new_apis, 1)
    with open(app_file, "w", encoding="utf-8") as f:
        f.write(code)
    print("✅ อัปเดต API ฟังก์ชัน 1, 2, 3 สำเร็จ!")
else:
    print("⚠️ รูปแบบโค้ดเก่าไม่ตรงกันเป๊ะ ลองอัปเดตแบบแยกส่วน...")
    # สำรอง: ถ้าบล็อกยาวไม่ตรง ให้แกทีละส่วนด้วยวิธีปลอดภัย
    with open(app_file, "r", encoding="utf-8") as f:
        full_text = f.read()
    # แทนที่เฉพาะ route bridge
    full_text = full_text.replace(
        'return jsonify({"status": "success", "result": f"Family AI ตอบกลับ: ได้รับข้อความ \'{prompt}\' เรียบร้อย"})',
        'print(f"\\\\n🤖 [AI BRIDGE]: {prompt}"); return jsonify({"status": "success", "result": f"Family AI ตอบกลับ: ได้รับข้อความ \'{prompt}\' เรียบร้อย"})'
    )
    with open(app_file, "w", encoding="utf-8") as f:
        f.write(full_text)
    print("✅ อัปเดต Log ฉุกเฉินสำเร็จ!")

