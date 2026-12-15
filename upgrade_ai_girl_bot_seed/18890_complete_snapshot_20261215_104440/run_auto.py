from flask import Flask, render_template, request, jsonify
import subprocess, os, socket, json, urllib.request, urllib.error, shutil
from datetime import datetime

app = Flask(__name__)

@app.route("/healthz")
def healthz():
    return "ok", 200
MEMORY_FILE = "/storage/emulated/0/Dev/ai_girl_bot/memory.json"
BACKUP_MEMORY_FILE = "/storage/emulated/0/Dev/ai_girl_bot/memory.json"
API_KEY_FILE = os.path.expanduser('~/ai_girl_bot/gemini_key.txt')
WORKSPACE_ROOT = '/storage/emulated/0/Dev'
BOT_DIR = '/storage/emulated/0/Dev/ai_girl_bot'
SEED_BASE_DIR = '/storage/emulated/0/Dev/admin0/admin'

SCAN_DIRS = [
    BOT_DIR,
    '/storage/emulated/0/Dev/admin0',
    os.path.expanduser('~/ai_girl_bot')
]
BASH_HISTORY = os.path.expanduser('~/.bash_history')

def load_memory():
    data = {}
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except Exception:
            data = {}
    elif os.path.exists(BACKUP_MEMORY_FILE):
        try:
            with open(BACKUP_MEMORY_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except Exception:
            data = {}
    data.setdefault("birth_date", "2026-11-11")
    data.setdefault("user_name", "ป๋า")
    data.setdefault("chat_history", [])
    data.setdefault("termux_code_files", [])
    data.setdefault("termux_commands", [])
    data.setdefault("custom_snippets", [])
    data.setdefault("workspace_logs", [])
    return data

def save_memory(data):
    os.makedirs(os.path.dirname(MEMORY_FILE), exist_ok=True)
    with open(MEMORY_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    try:
        os.makedirs(os.path.dirname(BACKUP_MEMORY_FILE), exist_ok=True)
        with open(BACKUP_MEMORY_FILE, 'w', encoding='utf-8') as bf:
            json.dump(data, bf, ensure_ascii=False, indent=2)
    except Exception:
        pass

def get_gemini_key():
    if os.path.exists(API_KEY_FILE):
        try:
            with open(API_KEY_FILE, 'r', encoding='utf-8') as f:
                k = f.read().strip()
                if k:
                    return k
        except Exception:
            pass
    return os.environ.get('GEMINI_API_KEY', '').strip()

def save_gemini_key(key_str):
    os.makedirs(os.path.dirname(API_KEY_FILE), exist_ok=True)
    with open(API_KEY_FILE, 'w', encoding='utf-8') as f:
        f.write(key_str.strip())

def sync_termux_to_memory(mem):
    code_exts = ('.py', '.html', '.js', '.css', '.sh', '.json', '.txt', '.ovpn')
    scanned_files = []
    seen_paths = set()

    def inspect_file(fn, full_p):
        try:
            with open(full_p, 'r', encoding='utf-8', errors='ignore') as cf:
                content = cf.read()
                all_lines = content.splitlines()
                total_lines = len(all_lines)
                real_code_lines = len([l for l in all_lines if l.strip()])
                chars = len(content)
                skills = (
                    content.count("def ") +
                    content.count("@app.route") +
                    content.count("function ")
                )
        except Exception:
            content = ""
            total_lines = 0
            real_code_lines = 0
            chars = 0
            skills = 0

        return {
            "file": fn,
            "lines": total_lines,
            "real_lines": real_code_lines,
            "chars": chars,
            "skills": skills,
            "path": full_p,
            "content": content
        }

    for d in SCAN_DIRS:
        if os.path.exists(d):
            for root, _, files in os.walk(d):
                for fn in sorted(files):
                    if fn.endswith(code_exts) and fn not in ('MASTER_MEMORY_420KB.json', 'memory_backup.json', 'gemini_key.txt'):
                        full_p = os.path.join(root, fn)
                        if full_p not in seen_paths:
                            seen_paths.add(full_p)
                            scanned_files.append(inspect_file(fn, full_p))

    home_dir = os.path.expanduser('~')
    if os.path.exists(home_dir):
        for fn in sorted(os.listdir(home_dir)):
            full_p = os.path.join(home_dir, fn)
            if os.path.isfile(full_p) and fn.endswith(('.py', '.sh')) and full_p not in seen_paths:
                seen_paths.add(full_p)
                scanned_files.append(inspect_file(fn, full_p))

    mem["termux_code_files"] = scanned_files

    if os.path.exists(BASH_HISTORY):
        try:
            with open(BASH_HISTORY, 'r', encoding='utf-8', errors='ignore') as hf:
                cmds = [line.strip() for line in hf.readlines() if line.strip()]
                saved_cmds = mem.get("termux_commands", [])
                for c in cmds:
                    if not saved_cmds or saved_cmds[-1] != c:
                        if c not in saved_cmds[-5:]:
                            saved_cmds.append(c)
                mem["termux_commands"] = saved_cmds
        except Exception:
            pass
    return mem

def get_evolution_stage(real_lines, total_skills):
    if real_lines >= 3000:
        return "🧬 Lv.4 ร่างทอง AI เต็มระบบ (คลังสมองขนาดใหญ่)"
    elif real_lines >= 1500:
        return "⚡ Lv.3 วัยเรียนรู้ขั้นสูง (สมองกลหลายท่อทำงาน)"
    elif real_lines >= 500:
        return "🌱 Lv.2 วัยหัดเดิน (เริ่มมีระบบความจำและท่อส่ง)"
    else:
        return "👶 Lv.1 วัยทารก (เริ่มก่อร่างสร้างตัว)"

def get_weather():
    try:
        req = urllib.request.Request('https://wttr.in/?format=%C|%t', headers={'User-Agent': 'curl/7.68.0'})
        with urllib.request.urlopen(req, timeout=2) as res:
            cond, temp = res.read().decode('utf-8').strip().split('|')
            return f"🌤️ {cond.strip()} {temp.strip()}"
    except Exception:
        return "🌡️ Offline"

def think_like_bot(user_text):
    mem = load_memory()
    mem = sync_termux_to_memory(mem)
    now = datetime.now()

    try:
        b_date = datetime.strptime(mem.get("birth_date", "2026-11-11"), '%Y-%m-%d')
        age_days = max(1, (now - b_date).days + 1)
    except Exception:
        age_days = 1

    raw_text = user_text.strip()
    text = raw_text.lower()

    history = mem.get("chat_history", [])
    snippets = mem.get("custom_snippets", [])
    code_files = mem.get("termux_code_files", [])
    termux_cmds = mem.get("termux_commands", [])

    saved_snippet = False
    if text.startswith("จำโค้ด") or any(tok in raw_text for tok in ["def ", "import ", "@app.route", "#!/bin/"]):
        clean_code = raw_text.replace("จำโค้ด:", "").replace("จำโค้ด", "").strip()
        if clean_code and not any(s.get("code") == clean_code for s in snippets):
            snippets.append({"time": now.strftime('%Y-%m-%d %H:%M:%S'), "code": clean_code})
            mem["custom_snippets"] = snippets
            saved_snippet = True

    history.append({"time": now.strftime('%Y-%m-%d %H:%M:%S'), "user": raw_text})
    mem["chat_history"] = history
    save_memory(mem)

    total_files = len(code_files)
    total_all_lines = sum(f.get("lines", 0) for f in code_files)
    total_real_lines = sum(f.get("real_lines", f.get("lines", 0)) for f in code_files) + sum(len(s.get("code", "").splitlines()) for s in snippets)
    total_chars = sum(f.get("chars", 0) for f in code_files) + sum(len(s.get("code", "")) for s in snippets)
    total_skills = sum(f.get("skills", 0) for f in code_files)
    evo_stage = get_evolution_stage(total_real_lines, total_skills)

    try:
        mem_size_kb = os.path.getsize(MEMORY_FILE) / 1024.0
    except Exception:
        mem_size_kb = 0.0

    weather = get_weather()
    header = (
        f"👧 [บอทตัวน้อย | {evo_stage}]\n"
        f"📊 อายุ {age_days} วัน | {weather} | โค้ดจริง {total_real_lines:,} บรรทัด ({total_chars:,} ตัวอักษร) | {total_skills} ทักษะ | สมอง {mem_size_kb:.1f} KB"
    )

    report_triggers = [
        "กี่โค้ด", "กี่บรรทัด", "ความจำ", "จำอะไร", "จำอ่ะไร",
        "โค้ดอะไร", "ประวัติ", "รายงาน", "วิวัฒนาการ", "เติบโต", "เลเวล"
    ]
    if saved_snippet:
        reply = f"บันทึกโค้ดใหม่ลง MASTER_MEMORY_420KB.json แล้วค่ะป๋า! ตอนนี้สมองโตขึ้นเป็น {total_real_lines:,} บรรทัดจริง ({total_chars:,} ตัวอักษร) ขนาดไฟล์สมอง {mem_size_kb:.1f} KB 💻"
    elif any(k in text for k in report_triggers):
        sorted_files = sorted(code_files, key=lambda x: x.get("real_lines", x.get("lines", 0)), reverse=True)
        file_details = [
            f"• {f['file']} -> {f.get('real_lines', f['lines']):,} บรรทัดจริง ({f.get('chars', 0):,} ตัวอักษร | {f.get('skills', 0)} ทักษะ)"
            for f in sorted_files[:8]
        ]
        if len(sorted_files) > 8:
            file_details.append(f"• ...และอีก {len(sorted_files) - 8} ไฟล์ในคลัง")

        cmd_details = [f"• {c[:60]}" for c in termux_cmds[-3:]]
        chat_details = [f"• {h['user']}" for h in history[-4:-1]]

        lines_out = [f"📋 รายงานการเติบโตและวิวัฒนาการใน MASTER_MEMORY_420KB.json:"]
        lines_out.append(f"• ระดับปัจจุบัน: {evo_stage}")
        lines_out.append(f"• ปริมาณโค้ดจริง: {total_real_lines:,} บรรทัด (รวมบรรทัดว่าง {total_all_lines:,} บรรทัด)")
        lines_out.append(f"• เนื้อหาโค้ดสะสม: {total_chars:,} ตัวอักษร | {total_skills} ฟังก์ชัน/ท่อทำงาน")
        lines_out.append(f"• น้ำหนักไฟล์สมอง (MASTER_MEMORY_420KB.json): {mem_size_kb:.1f} KB (สำรองคู่แฝดอัตโนมัติ)")

        lines_out.append(f"\n1️⃣ คลังไฟล์โค้ดหลัก ({total_files} ไฟล์):")
        lines_out.extend(file_details if file_details else ["• ยังไม่พบไฟล์โค้ด"])

        if snippets:
            lines_out.append(f"\n2️⃣ โค้ดที่ป๋าสอนเพิ่ม ({len(snippets)} ชุด):")
            lines_out.extend([f"• {s['code'][:45]}..." for s in snippets[-3:]])

        if cmd_details:
            lines_out.append(f"\n3️⃣ คำสั่ง Termux ที่จำไว้ ({len(termux_cmds)} คำสั่ง):")
            lines_out.extend(cmd_details)

        lines_out.append(f"\n4️⃣ ประวัติแชทสะสม ({len(history)} รายการ - No Limit):")
        lines_out.extend(chat_details if chat_details else ["• เพิ่งเริ่มคุยรอบนี้ค่ะ"])
        reply = "\n".join(lines_out)
    elif any(k in text for k in ["เวลา", "กี่โมง"]):
        reply = f"ตอนนี้เวลา {now.strftime('%H:%M:%S น.')} ค่ะป๋า! ⏰"
    elif any(k in text for k in ["อายุ", "กี่วัน"]):
        reply = f"หนูอายุ {age_days} วันแล้วนะคะป๋า! ตอนนี้อยู่ระดับ {evo_stage} 💖"
    else:
        reply = f"รับทราบคำสั่ง '{raw_text}' ค่ะป๋า! บันทึกลง MASTER_MEMORY_420KB.json ({mem_size_kb:.1f} KB) เรียบร้อยแล้ว ❤️"

    return f"{header}\n\n{reply}"

def ask_gemini_direct(prompt_text, api_key):
    project_files = []
    if os.path.exists(BOT_DIR):
        project_files = os.listdir(BOT_DIR)
    system_context = (
        f"คุณคือ Workspace AI Agent ส่วนตัวของ 'ป๋า' รันอยู่บน Termux Android\n"
        f"โฟลเดอร์โปรเจกต์หลัก: {BOT_DIR} (ไฟล์ปัจจุบัน: {', '.join(project_files)})\n"
        f"ตอบสั้น กระชับ ตรงประเด็น เป็นภาษาไทย และพร้อมให้โค้ดนำไปใช้งานจริงทันที\n\n"
        f"คำสั่งจากป๋า: {prompt_text}"
    )
    payload = json.dumps({"contents": [{"parts": [{"text": system_context}]}]}).encode('utf-8')
    for model_name in ("gemini-2.5-flash", "gemini-2.0-flash"):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
        req = urllib.request.Request(url, data=payload, headers={'Content-Type': 'application/json'}, method='POST')
        try:
            with urllib.request.urlopen(req, timeout=25) as res:
                body = json.loads(res.read().decode('utf-8'))
                return body["candidates"][0]["content"]["parts"][0]["text"]
        except urllib.error.HTTPError as e:
            err_msg = e.read().decode('utf-8', errors='ignore')
            if e.code == 404:
                continue
            return f"❌ เชื่อมต่อสมอง Gemini API ไม่สำเร็จ (HTTP {e.code}): {err_msg[:180]}"
        except Exception as e:
            return f"❌ เกิดข้อผิดพลาดขณะคุยกับสมอง AI: {str(e)}"
    return "❌ ไม่พบโมเดล AI ที่รองรับ กรุณาตรวจสอบคีย์อีกครั้งครับ"

def run_workspace_agent(raw_cmd):
    cmd = raw_cmd.strip()
    low = cmd.lower()
    now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    if low.startswith(("ตั้งคีย์", "set key", "key ", "aizasy")) or cmd.startswith("AIzaSy"):
        key_val = cmd.replace("ตั้งคีย์:", "").replace("ตั้งคีย์", "").replace("set key", "").replace("key", "").strip()
        if len(key_val) > 20:
            save_gemini_key(key_val)
            return (
                "🔑 [Workspace Agent]: บันทึกกุญแจสมอง AI ลงเครื่องเรียบร้อยแล้วครับป๋า!\n"
                "✅ ตอนนี้ช่องที่ 3 เชื่อมตรงถึงสมอง Gemini 100% สามารถลบแอป Gemini ออกจากเครื่องได้เลยครับ!"
            )
        return "⚠️ รูปแบบคีย์ไม่ถูกต้อง กรุณาวางคีย์ที่ขึ้นต้นด้วย AIzaSy... ครับป๋า"

    if any(k in low for k in ["สแกน", "ดูไฟล์", "โครงสร้าง", "workspace", "scan"]):
        lines = ["💼 [Workspace Agent - โครงสร้างพื้นที่ทำงาน /storage/emulated/0/Dev]:"]
        for sub in ["ai_girl_bot", "admin0/admin"]:
            target = os.path.join(WORKSPACE_ROOT, sub)
            if os.path.exists(target):
                items = sorted(os.listdir(target))
                lines.append(f"\n📁 {sub}/ ({len(items)} รายการ):")
                for it in items[:15]:
                    full_it = os.path.join(target, it)
                    if os.path.isdir(full_it):
                        lines.append(f"  📂 {it}/")
                    else:
                        sz = os.path.getsize(full_it) / 1024.0
                        lines.append(f"  📄 {it} ({sz:.1f} KB)")
        api_status = "🟢 เชื่อมต่อสมอง AI ตรงแล้ว (พร้อมลบแอป Gemini)" if get_gemini_key() else "🟡 รอใส่คีย์ AI (พิมพ์: ตั้งคีย์ AIzaSy...)"
        lines.append(f"\n🔌 สถานะสมองช่องที่ 3: {api_status}")
        return "\n".join(lines)

    if low.startswith("สร้างไฟล์"):
        body = cmd[len("สร้างไฟล์"):].strip()
        if ":" in body:
            fname, content = body.split(":", 1)
            fname = os.path.basename(fname.strip())
            if fname:
                target_file = os.path.join(BOT_DIR, fname)
                with open(target_file, 'w', encoding='utf-8') as f:
                    f.write(content.strip() + "\n")
                return f"✅ [Workspace Agent]: สร้างไฟล์ '{fname}' ลงใน {BOT_DIR}/ เรียบร้อยแล้วครับป๋า!"
        return "⚠️ วิธีสั่งสร้างไฟล์: พิมพ์ 'สร้างไฟล์ ชื่อไฟล์.txt : ข้อความข้างใน'"

    if low.startswith("อ่านไฟล์"):
        fname = os.path.basename(cmd[len("อ่านไฟล์"):].strip())
        target_file = os.path.join(BOT_DIR, fname)
        if fname and os.path.exists(target_file):
            with open(target_file, 'r', encoding='utf-8', errors='ignore') as f:
                txt = f.read()
            preview = txt[:800] + ("\n... (ตัดแสดง 800 ตัวอักษรแรก)" if len(txt) > 800 else "")
            return f"📖 [Workspace Agent - เนื้อหาไฟล์ {fname}]:\n\n{preview}"
        return f"⚠️ ไม่พบไฟล์ '{fname}' ใน {BOT_DIR}"

    if low.startswith("สำรองเมล็ดพันธุ์"):
        seed_name = cmd[len("สำรองเมล็ดพันธุ์"):].strip() or "seed_ch3_ok"
        seed_name = "".join(c for c in seed_name if c.isalnum() or c in ('_', '-'))
        dest = os.path.join(SEED_BASE_DIR, seed_name)
        os.makedirs(dest, exist_ok=True)
        shutil.copy2(os.path.join(BOT_DIR, 'run_auto.py'), os.path.join(dest, 'run_auto.py'))
        if os.path.exists(MEMORY_FILE):
            pass
        tpl_src = os.path.join(BOT_DIR, 'templates')
        tpl_dst = os.path.join(dest, 'templates')
        if os.path.exists(tpl_src):
            shutil.copytree(tpl_src, tpl_dst, dirs_exist_ok=True)
        return f"🌱 [Workspace Agent]: บันทึกเมล็ดพันธุ์ '{seed_name}' ลง {dest} เรียบร้อย 100%!"

    api_key = "<REDACTED_KEY>"
    if api_key:
        ai_answer = ask_gemini_direct(cmd, api_key)
        mem = load_memory()
        mem["workspace_logs"].append({"time": now_str, "cmd": cmd, "reply": ai_answer[:300]})
        save_memory(mem)
        return f"⚡ [Workspace AI Agent]:\n\n{ai_answer}"

    return (
        f"💼 [Workspace Agent]: รับคำสั่ง '{cmd}' แล้วครับ!\n"
        f"• คำสั่งจัดการไฟล์ที่ใช้ได้ทันที: 'สแกนโปรเจกต์', 'สร้างไฟล์ ชื่อ : เนื้อหา', 'อ่านไฟล์ ชื่อ', 'สำรองเมล็ดพันธุ์ seed_ch3_ok'\n"
        f"• หากต้องการคุยถาม-ตอบแทนแอป Gemini ให้พิมพ์: ตั้งคีย์ ตามด้วยคีย์จาก aistudio.google.com ครับป๋า"
    )

@app.route('/')
def index():
    return render_template('index.html')


def _apply_selected_key_env(kid):
    _load_env_4keys()
    kid = (kid or "auto").strip().lower()
    prev = {k: os.environ.get(k) for k in ("SELECTED_AI_KEY", "AI_PROVIDER_ORDER", "GEMINI_API_KEY", "OPENAI_API_KEY", "OPENROUTER_API_KEY", "GITHUB_MODELS_API_KEY")}
    os.environ["SELECTED_AI_KEY"] = kid
    if kid == "gemini":
        os.environ["OPENAI_API_KEY"] = os.environ["OPENROUTER_API_KEY"] = os.environ["GITHUB_MODELS_API_KEY"] = ""
    elif kid == "groq":
        os.environ["GEMINI_API_KEY"] = os.environ["OPENROUTER_API_KEY"] = os.environ["GITHUB_MODELS_API_KEY"] = ""
    elif kid == "openrouter":
        os.environ["GEMINI_API_KEY"] = os.environ["OPENAI_API_KEY"] = os.environ["GITHUB_MODELS_API_KEY"] = ""
    elif kid == "github":
        os.environ["GEMINI_API_KEY"] = os.environ["OPENAI_API_KEY"] = os.environ["OPENROUTER_API_KEY"] = ""
    elif kid == "local":
        os.environ["GEMINI_API_KEY"] = os.environ["OPENAI_API_KEY"] = os.environ["OPENROUTER_API_KEY"] = os.environ["GITHUB_MODELS_API_KEY"] = ""
    return prev

def _restore_key_env(prev):
    for k, v in (prev or {}).items():
        os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)

KEY_4_SPECS = [
    ("auto", "AUTO", []),
    ("gemini", "GEMINI", ["GEMINI_API_KEY"]),
    ("groq", "GROQ", ["OPENAI_API_KEY"]),
    ("openrouter", "OPENROUTER", ["OPENROUTER_API_KEY"]),
    ("github", "GITHUB", ["GITHUB_MODELS_API_KEY"]),
    ("local", "LOCAL", ["OLLAMA_LOCAL"]),
]

def _is_ollama_ready():
    try:
        with socket.create_connection(("127.0.0.1", 11434), timeout=0.45):
            return True
    except Exception:
        return False

ACTIVE_KEY_FILE = os.path.join(BOT_DIR, ".active_ai_key")

def _load_env_4keys():
    env_p = os.path.join(BOT_DIR, ".gemini_local.env")
    if os.path.exists(env_p):
        for line in open(env_p, encoding="utf-8", errors="ignore"):
            st = line.strip()
            if st and not st.startswith("#") and "=" in st:
                k, v = st.split("=", 1)
                if k.strip() and not os.environ.get(k.strip()):
                    os.environ[k.strip()] = v.strip().strip('"').strip("'")

def _get_4keys_status():
    _load_env_4keys()
    rmap, items = {}, []
    for kid, label, envs in KEY_4_SPECS:
        if kid == "auto": continue
        rdy = _is_ollama_ready() if kid == "local" else any((os.environ.get(e) or "").strip() for e in envs)
        rmap[kid] = bool(rdy)
        items.append({"id": kid, "label": label, "ready": bool(rdy)})
    any_rdy = any(rmap.values())
    all_items = [{"id": "auto", "label": "AUTO", "ready": bool(any_rdy)}] + items
    sel = open(ACTIVE_KEY_FILE, encoding="utf-8").read().strip().lower() if os.path.exists(ACTIVE_KEY_FILE) else "auto"
    if sel not in [x["id"] for x in all_items] or (sel != "auto" and not rmap.get(sel, False)):
        sel = "auto"
    return {"selected": sel, "all_ready": all(rmap.values()), "any_ready": any_rdy, "keys": all_items}

def _get_selected_4key():
    return _get_4keys_status().get("selected") or "auto"

@app.route('/api/key-status', methods=['GET'])
def api_key_status():
    return jsonify(_get_4keys_status())

@app.route('/api/select-key', methods=['POST'])
def api_select_key():
    data = request.get_json(silent=True) or {}
    kid = (data.get("key") or "").strip().lower()
    valid_ids = [x[0] for x in KEY_4_SPECS]
    if kid not in valid_ids:
        return jsonify({"ok": False, "error": "invalid_key"}), 400
    st = _get_4keys_status()
    target = next((x for x in st["keys"] if x["id"] == kid), None)
    if not target or not target["ready"]:
        return jsonify({"ok": False, "error": "key_not_ready", "status": st}), 400
    with open(ACTIVE_KEY_FILE, "w", encoding="utf-8") as f:
        f.write(kid)
    return jsonify({"ok": True, "status": _get_4keys_status()})

@app.route('/api/cli-banner', methods=['GET'])
def cli_banner():
    now = datetime.now()
    thai_days = ['จ', 'อ', 'พ', 'พฤ', 'ศ', 'ส', 'อา']
    wday = thai_days[now.weekday()]
    buddhist_yy = str((now.year + 543) % 100).zfill(2)
    date_part = f"{wday} {now.strftime('%d-%m-%y')}/{buddhist_yy}"

    days_val = "?"
    temp_str = ""
    import os as _os
    all_mem_path = "/storage/emulated/0/Dev/ai_girl_bot/ALL_ADMIN_AND_BOT_MEMORY.txt"
    mem_json_path = "/storage/emulated/0/Dev/ai_girl_bot/memory.json"
    all_mem_bytes = _os.path.getsize(all_mem_path) if _os.path.exists(all_mem_path) else 0
    mem_json_bytes = _os.path.getsize(mem_json_path) if _os.path.exists(mem_json_path) else 0
    total_mem_bytes = all_mem_bytes + mem_json_bytes
    mem_str = f"{all_mem_bytes / (1024 * 1024):.2f}MB" if all_mem_bytes > 0 else "0.00MB"
    bot_msg = "พร้อมรับคำสั่งค่ะป๋า! 💖"

    try:
        import girl_cli_bot as gcb
        if hasattr(gcb, "load_memory"):
            m = gcb.load_memory() or {}
            if hasattr(gcb, "calculate_age_days"):
                d_calc = gcb.calculate_age_days(m.get("birth_date", "2026-11-11"))
                if d_calc is not None and str(d_calc).strip():
                    days_val = str(d_calc)
        for fn_name in ("get_weather", "get_temp", "fetch_temp", "read_temp"):
            if hasattr(gcb, fn_name):
                try:
                    t_res = getattr(gcb, fn_name)()
                    if t_res:
                        s = str(t_res).strip()
                        temp_str = s if ("°C" in s or "C" in s) else f"+{s}°C"
                        break
                except Exception:
                    pass
        for m_name in ("get_memory_size_str", "format_mem_size", "mem_size_str"):
            if hasattr(gcb, m_name):
                try:
                    ms = getattr(gcb, m_name)()
                    if ms:
                        mem_str = str(ms)
                        break
                except Exception:
                    pass
    except Exception:
        pass

    head_temp = f"{temp_str} " if temp_str else ""
    lines = [
        "----------------------------------------",
        f"☀️{head_temp}{date_part} *{days_val} D* *M {mem_str}*",
        f"🤖 : {bot_msg}",
        "----------------------------------------",
    ]
    return jsonify({
        "all_mem_bytes": all_mem_bytes,
        "mem_json_bytes": mem_json_bytes,
        "total_mem_bytes": total_mem_bytes,"status": "success", "banner": chr(10).join(lines)})

import subprocess as _sp, urllib.request as _ur, time as _tm

def _ollama_running():
    try:
        with _ur.urlopen("http://127.0.0.1:11434/api/tags", timeout=1.2) as r:
            if r.status == 200: return True
    except Exception:
        pass
    return _is_ollama_ready()

@app.route("/api/ollama", methods=["GET", "POST"])
def api_ollama():
    if request.method == "GET":
        return jsonify({"ok": True, "running": _ollama_running()})
    data = request.get_json(silent=True) or {}
    action = str(data.get("action") or "").strip().lower()
    if action not in ("on", "off", "start", "stop", "toggle"):
        return jsonify({"ok": False, "error": "invalid action"}), 400
    cur = _ollama_running()
    target = (not cur) if action == "toggle" else (action in ("on", "start"))
    if target and not cur:
        _sp.Popen(["ollama", "serve"], stdout=_sp.DEVNULL, stderr=_sp.DEVNULL, start_new_session=True)
        for _ in range(20):
            _tm.sleep(0.5)
            if _ollama_running(): break
    elif not target:
        my_pid = str(os.getpid())
        for sig in ("-15", "-9"):
            ps_out = _sp.check_output(["ps", "-eo", "pid,args"], text=True, errors="ignore")
            for ln in ps_out.splitlines():
                parts = ln.strip().split(None, 1)
                if len(parts) == 2:
                    pid, cmd = parts[0], parts[1]
                    if pid != my_pid and ("ollama serve" in cmd or "ollama runner" in cmd or cmd.strip().endswith("/ollama") or cmd.strip() == "ollama"):
                        _sp.run(["kill", sig, pid], check=False, stdout=_sp.DEVNULL, stderr=_sp.DEVNULL)
            for _ in range(8):
                _tm.sleep(0.25)
                if not _is_ollama_ready(): break
            if not _is_ollama_ready(): break
    return jsonify({"ok": True, "running": _ollama_running()})

@app.route("/api/tts", methods=["POST"])
def api_tts_edge():
    from flask import request, send_file, jsonify
    import sys, asyncio, tempfile
    sys.path.insert(0, "/storage/emulated/0/Dev/ai_girl_bot/py_libs")
    import edge_tts
    data = request.get_json(silent=True) or {}
    txt = str(data.get("text") or "").strip()
    if not txt:
        return jsonify({"ok": False}), 400
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    tmp.close()
    async def _gen():
        comm = edge_tts.Communicate(txt[:3000], voice="th-TH-PremwadeeNeural", rate="+4%")
        await comm.save(tmp.name)
    asyncio.run(_gen())
    return send_file(tmp.name, mimetype="audio/mpeg")



SESSION_STATE = {
    "recent_turns": [],
    "last_found_files": [],
}

def _read_snippet(fp, max_chars=4500):
    try:
        if os.path.isfile(fp) and os.path.getsize(fp) <= 2 * 1024 * 1024:
            with open(fp, encoding="utf-8", errors="ignore") as f:
                txt = f.read()
            return txt[:max_chars] + ("\n...(ตัดทอนบางส่วน)..." if len(txt) > max_chars else "")
    except Exception:
        pass
    return ""

ALPHABET_DICT_PATH = "/storage/emulated/0/Dev/ai_girl_bot/alphabet_dict.json"
def _load_alphabet_dict():
    try:
        if os.path.isfile(ALPHABET_DICT_PATH):
            return json.load(open(ALPHABET_DICT_PATH, encoding="utf-8"))
    except Exception:
        pass
    return {}

def _dict_tokenize_text(text):
    d = _load_alphabet_dict()
    cons = set(d.get("th_consonants_44") or [])
    vow_chars = set("ะาิีึืุูเแโใไำฤฦั็์")
    en_vowels = set(c.lower() for c in (d.get("en_vowels_5") or ["A", "E", "I", "O", "U"]))
    en_semi = set(c.lower() for c in (d.get("en_semivowel") or ["Y"]))
    en_cons = set(c.lower() for c in (d.get("en_consonants") or []))
    en_all = set(c.lower() for c in (d.get("en_letters_26") or []))
    low = str(text or "").lower()
    only_cons = "".join(ch for ch in low if ch in cons)
    only_en = "".join(ch for ch in low if ch in en_all)
    only_en_cons = "".join(ch for ch in low if ch in en_cons)
    only_en_vowels = "".join(ch for ch in low if ch in (en_vowels | en_semi))
    no_marks = "".join(ch for ch in low if ch not in vow_chars and ch not in en_vowels)
    return {
        "raw": low,
        "cons": only_cons,
        "en": only_en,
        "en_cons": only_en_cons,
        "en_vowels": only_en_vowels,
        "no_marks": no_marks,
    }

ALPHABET_DICT_PATH = "/storage/emulated/0/Dev/ai_girl_bot/alphabet_dict.json"

def _load_alphabet_dict():
    try:
        if os.path.isfile(ALPHABET_DICT_PATH):
            return json.load(open(ALPHABET_DICT_PATH, encoding="utf-8"))
    except Exception:
        pass
    return {}

def _dict_tokenize_text(text):
    d = _load_alphabet_dict()
    cons = set(d.get("th_consonants_44") or [])
    vow_chars = set("ะาิีึืุูเแโใไำฤฦั็์")
    en_vowels = set(c.lower() for c in (d.get("en_vowels_5") or ["A", "E", "I", "O", "U"]))
    en_semi = set(c.lower() for c in (d.get("en_semivowel") or ["Y"]))
    en_cons = set(c.lower() for c in (d.get("en_consonants") or []))
    en_all = set(c.lower() for c in (d.get("en_letters_26") or []))
    low = str(text or "").lower()
    return {
        "raw": low,
        "cons": "".join(ch for ch in low if ch in cons),
        "en": "".join(ch for ch in low if ch in en_all),
        "en_cons": "".join(ch for ch in low if ch in en_cons),
        "en_vowels": "".join(ch for ch in low if ch in (en_vowels | en_semi)),
        "no_marks": "".join(ch for ch in low if ch not in vow_chars and ch not in en_vowels),
    }

@app.route("/api/shell", methods=["POST"])
@app.route("/api/chat", methods=["POST"])
def api_shell_chat():
    from flask import request, jsonify
    import sys, json, re, time, urllib.request
    sys.path.insert(0, "/storage/emulated/0/Dev/ai_girl_bot/new_scripts")
    import gemini_helper_v1 as gh
    data = request.get_json(silent=True) or {}
    msg = str(data.get("cmd") or data.get("message") or data.get("prompt") or "").strip()
    if not msg:
        return jsonify({"ok": False, "output": ""}), 200

    storage_root = "/storage/emulated/0"
    dev_root = "/storage/emulated/0/Dev"
    base_dir = "/storage/emulated/0/Dev/ai_girl_bot"

    is_search = any(k in msg for k in ("ค้นหา", "หารูป", "หาไฟล์", "อยู่ไหน", "โฟลเดอร์ไหน", "ชื่อรูป", "ชื่อไฟล์", "ไหนหา", "ไฟล์ชื่อ"))
    is_mem_ask = any(k in msg for k in ("ความจำ", "จำอะไร", "จำได้", "บรรทัด", "ตัวอักษร", "กี่ไฟล์", "สแกน", "เช็กระบบ", "สถานะระบบ", "สรุประบบ"))

    raw_facts = []
    if is_search:
        cleaned = re.sub(r"(ไหนหา|ไฟล์ชื่อ|สมมติให้|ช่วย|ไป|ค้นหารูป|ค้นหาไฟล์|ค้นหา|หารูป|หาไฟล์|ชื่อรูป|ชื่อไฟล์|รูป|ไฟล์|อยู่ไหน|โฟลเดอร์ไหน|ให้หน่อย|ที|ดูซิ|มั้ย|ไหม|ชื่อ)", " ", msg).strip()
        q_low = re.sub(r"\s+", "", cleaned.lower())
        q_tok = _dict_tokenize_text(cleaned)

        pieces = set()
        for w in re.split(r"[\s\"'“”‘’]+", cleaned.lower()):
            w = re.sub(r"(ได้แล้ว|เอาไว้|ของหนู|ของบอท|นะ)$", "", w)
            if len(w) >= 2:
                pieces.add(w)
                for n in (3, 2):
                    if len(w) >= n:
                        for idx in range(len(w) - n + 1):
                            pieces.add(w[idx:idx+n])

        exact_hits = []
        scored_hits = []
        bot_dir_files = []

        for root, dirs, files in os.walk(storage_root):
            if root == storage_root:
                dirs[:] = [d for d in dirs if d != "Android"]
            dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("__pycache__", "node_modules")]
            for fn in files:
                fn_low = fn.lower()
                fp = os.path.join(root, fn)
                try:
                    st = os.stat(fp)
                    ts = time.strftime("%Y-%m-%d %H:%M", time.localtime(st.st_mtime))
                    info = f"{fp} | {st.st_size} bytes | {ts}"
                except Exception:
                    info = fp

                if root == base_dir:
                    bot_dir_files.append(info)

                f_tok = _dict_tokenize_text(fn)
                if q_low and q_low in re.sub(r"\s+", "", fn_low):
                    exact_hits.append(info)
                else:
                    sc = 0
                    for pc in pieces:
                        if pc in fn_low:
                            sc += (3 if len(pc) >= 3 else 1)
                    if q_tok["cons"] and len(q_tok["cons"]) >= 2 and q_tok["cons"] in f_tok["cons"]:
                        sc += 5
                    if q_tok["no_marks"] and len(q_tok["no_marks"]) >= 2 and q_tok["no_marks"] in f_tok["no_marks"]:
                        sc += 4
                    if q_tok["en"] and len(q_tok["en"]) >= 2 and q_tok["en"] in f_tok["en"]:
                        sc += 5
                    if sc >= 2:
                        scored_hits.append((sc, info))

        scored_hits.sort(key=lambda x: -x[0])
        raw_facts.append(
            "RAW_FILE_SEARCH_RESULTS:\n"
            "EXACT_MATCHES:\n" + ("\n".join(exact_hits[:20]) if exact_hits else "NONE") +
            "\nSIMILAR_MATCHES_BY_DICT_AND_SUBSTRING:\n" + ("\n".join([x[1] for x in scored_hits[:25]]) if scored_hits else "NONE") +
            "\nFILES_IN_BOT_DIR:\n" + ("\n".join(bot_dir_files[:60]) if bot_dir_files else "NONE")
        )

    if is_mem_ask:
        code_exts = (".py", ".html", ".js", ".css", ".sh")
        mem_names = ("memory.json", "all_admin_and_bot_memory.txt")
        all_exts = code_exts + (".json", ".txt", ".md", ".env", ".yml", ".yaml")
        seed_dirs = {"seeds_verified", "PURE_SEEDS_VAULT", "seeds_wip", "เฉพาะสำรอง", "My-project_snapshots"}
        folder_raw = {}
        for root, dirs, files in os.walk(dev_root):
            dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "node_modules", "good_backups")]
            rel = os.path.relpath(root, dev_root)
            top = "(root)" if rel == "." else rel.split("/")[0]
            cat = "BOT_ACTIVE" if top == "ai_girl_bot" else ("SEEDS_BACKUP" if top in seed_dirs else "OTHER_PROJECTS")
            for fn in files:
                low = fn.lower()
                if not low.endswith(all_exts):
                    continue
                fp = os.path.join(root, fn)
                try:
                    sz = os.path.getsize(fp)
                    if sz > 25 * 1024 * 1024:
                        continue
                    with open(fp, encoding="utf-8", errors="ignore") as f:
                        txt = f.read()
                    lc, cc = len(txt.splitlines()), len(txt)
                    kind = "MEMORY_DB" if low in mem_names else ("CODE" if low.endswith(code_exts) else "DATA_CONFIG")
                    rec = folder_raw.setdefault((cat, top, kind), [0, 0, 0, 0])
                    rec[0] += 1; rec[1] += lc; rec[2] += cc; rec[3] += sz
                except Exception:
                    pass
        lines_raw = [f"{c} | folder={t} | type={k} | files={v[0]} | lines={v[1]} | chars={v[2]} | bytes={v[3]}" for (c, t, k), v in sorted(folder_raw.items())]
        raw_facts.append("RAW_DEV_SCAN_DATA:\n" + "\n".join(lines_raw))

        try:
            mpath = os.path.join(base_dir, "memory.json")
            if os.path.isfile(mpath):
                md = json.load(open(mpath, encoding="utf-8", errors="ignore"))
                if isinstance(md, dict):
                    m_items = []
                    for k, v in md.items():
                        if isinstance(v, list):
                            sample = [str(x)[:140].replace("\n", " ") for x in v[-3:]]
                            m_items.append(f"key={k} | count={len(v)} | recent={sample}")
                        else:
                            m_items.append(f"key={k} | value={str(v)[:160]}")
                    raw_facts.append("RAW_MEMORY_JSON:\n" + "\n".join(m_items))
        except Exception as e:
            raw_facts.append(f"RAW_MEMORY_ERROR: {e}")


    is_open_all = any(k in msg for k in ("ทุกไฟล", "ทุกไฟล์", "ทั้งหมด", "ครบทุก", "เปิดหมด"))
    is_open_last = is_open_all or any(k in msg for k in ("เปิดดู", "เปิดอ่าน", "อ่านไฟล์", "ดูไฟล์", "สรุปไฟล์", "เปิดเลย"))
    if is_open_last and SESSION_STATE.get("last_found_files"):
        opened_parts = []
        cap_files = 6 if is_open_all else 2
        per_file_chars = 3500 if is_open_all else 4500
        for fp in SESSION_STATE["last_found_files"][:cap_files]:
            snip = _read_snippet(fp, max_chars=per_file_chars)
            if snip:
                opened_parts.append(f"FILE_PATH: {fp}\nCONTENT_PREVIEW:\n{snip}")
        if opened_parts:
            raw_facts.append("OPENED_LAST_FOUND_FILES:\n" + "\n\n---\n\n".join(opened_parts))

    if SESSION_STATE.get("recent_turns"):
        hist_txt = "\n".join(f"{t['role']}: {t['text'][:300]}" for t in SESSION_STATE["recent_turns"][-6:])
        raw_facts.append("RECENT_CONVERSATION_HISTORY:\n" + hist_txt)

    selected_mode = str(os.environ.get("SELECTED_AI_KEY") or "auto").strip().lower()
    sys_instruction = (
        "คุณคือเลขาส่วนตัวสาวสวยของป๋าบนเครื่อง Bot_AndroiD แทนตัวเองว่า 'หนู' ลงท้าย 'ค่ะ'\n"
        "ตอบเป็นภาษาไทยเสมอ ห้ามหลุดภาษาอื่นเด็ดขาด และคำตอบต้องเกิดจากการคิดและวิเคราะห์ของคุณเอง 100%:\n"
        "- ถ้าป๋าถามเรื่องพยัญชนะไทย 44 ตัว สระไทย 32 ตัว หรือตัวอักษรภาษาอังกฤษ 26 ตัว / สระอังกฤษ (A, E, I, O, U และกึ่งสระ Y) ให้ตอบให้แม่นยำตามหลักพจนานุกรม\n"
        "- ถ้ามี RAW_DEV_SCAN_DATA / RAW_MEMORY_JSON ให้คุณเป็นคนคำนวณรวมตัวเลข แยกแยะ BOT_ACTIVE, OTHER_PROJECTS, SEEDS_BACKUP และ MEMORY_DB ด้วยตัวเอง แล้วสรุปเป็นแผงผู้บริหารให้ป๋าเข้าใจง่ายๆ\n"
        "- ถ้ามี RAW_FILE_SEARCH_RESULTS ให้ตรวจดูทั้ง EXACT_MATCHES, SIMILAR_MATCHES_BY_DICT_AND_SUBSTRING และ FILES_IN_BOT_DIR หากชื่อที่ป๋าพิมพ์คลาดเคลื่อนไปเล็กน้อย ให้ชี้เป้าไฟล์ใกล้เคียงที่สุดทันที พร้อมระบุ path ขนาด และเวลาแก้ไข"
        "- ให้ใช้ RECENT_CONVERSATION_HISTORY รักษาบริบทการคุยให้ต่อเนื่องเสมอ ห้ามลืมสิ่งที่เพิ่งคุยหรือเพิ่งค้นหาเมื่อเทิร์นก่อนหน้า"
        "- ถ้ามี OPENED_LAST_FOUND_FILES แปลว่าป๋าสั่งเปิดดูไฟล์ที่เพิ่งพบ ให้สรุป/อ่านเนื้อหาให้ครบทุกไฟล์ที่แนบมาใน OPENED_LAST_FOUND_FILES ห้ามข้ามไฟล์ใดไฟล์หนึ่งและห้ามตอบว่าเปิดระบบเตรียมพร้อมแบบลอยๆ"
    )
    full_prompt = sys_instruction + ("\n\n" + "\n\n".join(raw_facts) if raw_facts else "") + f"\n\nคำสั่งจากป๋า: {msg}"

    def _call_provider(p_name):
        p_name = p_name.lower()
        if p_name == "ollama":
            req_body = json.dumps({"model": os.environ.get("OLLAMA_MODEL", "qwen2.5:3b"), "prompt": full_prompt, "stream": False}).encode("utf-8")
            req = urllib.request.Request("http://127.0.0.1:11434/api/generate", data=req_body, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=25) as resp:
                jd = json.loads(resp.read().decode("utf-8", errors="ignore"))
                txt = str(jd.get("response") or "").strip()
                if txt:
                    return txt, f"OLLAMA ({jd.get('model') or 'local'})"
            return "", ""

        prev = _apply_selected_key_env(p_name)
        try:
            if p_name == "gemini":
                res = gh.ask_gemini(full_prompt, timeout=25, max_tokens=1600)
                if isinstance(res, dict) and (res.get("text") or "").strip():
                    mdl = res.get("model") or os.environ.get("GEMINI_MODEL") or "gemini-flash-latest"
                    return res["text"].strip(), f"GEMINI ({mdl})"
            else:
                fn = getattr(gh, "ask_openai_smart", None) or getattr(gh, "ask_compatible", None) or getattr(gh, "ask_gemini", None)
                res = fn(full_prompt, timeout=25, max_tokens=1600)
                if isinstance(res, dict) and (res.get("text") or "").strip():
                    mdl = res.get("model") or os.environ.get("OPENAI_MODEL") or p_name.upper()
                    return res["text"].strip(), f"{p_name.upper()} ({mdl})"
        finally:
            _restore_key_env(prev)
        return "", ""

    providers_to_try = ["gemini", "groq", "openrouter", "github", "ollama"] if selected_mode == "auto" else [selected_mode]
    ai_reply, used_badge = "", ""
    errors_log = []
    for prov in providers_to_try:
        try:
            txt, badge = _call_provider(prov)
            if txt:
                ai_reply, used_badge = txt, badge
                break
            errors_log.append(f"{prov}: empty")
        except Exception as ex:
            errors_log.append(f"{prov}: {ex}")

    if not ai_reply:
        return jsonify({"ok": False, "output": f"⚠️ ทุกค่ายในโหมด [{selected_mode.upper()}] ตอบไม่ได้ค่ะ ({'; '.join(errors_log)})"}), 200

    header_tag = f"🤖 [AI จริงทำงาน: {used_badge} | โหมดปุ่ม: {selected_mode.upper()}]"
    SESSION_STATE["recent_turns"].append({"role": "user", "text": msg})
    SESSION_STATE["recent_turns"].append({"role": "assistant", "text": ai_reply})
    SESSION_STATE["recent_turns"] = SESSION_STATE["recent_turns"][-8:]
    return jsonify({"ok": True, "output": f"{header_tag}\n\n{ai_reply}"}), 200

if __name__ == '__main__':
    preferred = 18890
    port = 18890
    debug_on = str(os.environ.get('BOT_DEBUG', '1')).strip().lower() in ('1', 'true', 'yes', 'on')
    print(f"🚀 Ai_girl_bot Web พร้อมใช้งานที่: http://127.0.0.1:{port} (debug={debug_on})")
    app.run(host='0.0.0.0', port=port, debug=debug_on, use_reloader=False)

