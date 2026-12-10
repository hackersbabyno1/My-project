with open('app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
for i, line in enumerate(lines):
    # ตัดตั้งแต่บรรทัดที่ 186 เป็นต้นไปออก เพื่อเขียนใหม่ให้สะอาด
    if i + 1 >= 186:
        break
    new_lines.append(line)

# เขียนโครงสร้างที่ถูกต้องสมบูรณ์ลงไปแทนที่
clean_tail = '''
# 6. Admin External Storage
@app.route("/api/option6", methods=["GET"])
def api_option6():
    import subprocess
    target = "/storage/emulated/0/Dev"
    res = subprocess.getoutput(f"ls -la {target}")
    return jsonify({"status": "success", "result": f"📂 Admin External Storage: {target}\\n\\n{res}"})

# 7. Vision Batch & Index Dashboard
@app.route("/api/vision_index", methods=["GET"])
def api_vision_index():
    import json
    p = "/storage/emulated/0/Dev/Full_Admin_Control/vision_batch_index.json"
    d = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []
    return jsonify({
        "status": "success", 
        "total_images": len(d), 
        "total_size_mb": round(sum(x.get("size_bytes", 0) for x in d) / 1048576, 2), 
        "items": d
    })

@app.route("/api/vision_img", methods=["GET"])
def api_vision_img():
    from flask import send_file
    p = request.args.get("path", "")
    return send_file(p) if p and os.path.isfile(p) else ("Not Found", 404)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=18888, debug=True)
'''

new_lines.append(clean_tail)

with open('app.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print('✅ จัดระเบียบและทำความสะอาด app.py เรียบร้อยแล้วครับป๋า!')
