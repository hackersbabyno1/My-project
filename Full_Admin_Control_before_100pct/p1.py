import shutil
b = "/storage/emulated/0/Dev/ai_workspace_ch3"
shutil.copy2(f"{b}/backups/app_backup_stable.py", f"{b}/app.py")
shutil.copy2(f"{b}/backups/index_backup_stable.html", f"{b}/templates/index.html")
code = open(f"{b}/app.py", encoding="utf-8").read()
api = '''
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

if __name__ == "__main__":'''
open(f"{b}/app.py", "w", encoding="utf-8").write(code.replace('if __name__ == "__main__":', api, 1))
print("Step 1 OK")
