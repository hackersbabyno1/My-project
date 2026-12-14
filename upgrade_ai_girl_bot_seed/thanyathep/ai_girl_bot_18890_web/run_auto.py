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
    prev = {
        "AI_PROVIDER_ORDER": os.environ.get("AI_PROVIDER_ORDER"),
        "GEMINI_API_KEY": os.environ.get("GEMINI_API_KEY"),
        "OPENAI_API_KEY": os.environ.get("OPENAI_API_KEY"),
        "OPENROUTER_API_KEY": os.environ.get("OPENROUTER_API_KEY"),
        "GITHUB_MODELS_API_KEY": os.environ.get("GITHUB_MODELS_API_KEY"),
    }
    if kid == "gemini":
        os.environ["AI_PROVIDER_ORDER"] = "gemini,openai,extra"
    elif kid == "groq" and (os.environ.get("OPENAI_API_KEY") or "").strip():
        os.environ["GEMINI_API_KEY"] = ""
        os.environ["AI_PROVIDER_ORDER"] = "openai,gemini,extra"
    elif kid == "openrouter" and (os.environ.get("OPENROUTER_API_KEY") or "").strip():
        os.environ["GEMINI_API_KEY"] = ""
        os.environ["OPENAI_API_KEY"] = ""
        os.environ["GITHUB_MODELS_API_KEY"] = ""
        os.environ["AI_PROVIDER_ORDER"] = "extra,gemini,openai"
    elif kid == "github" and (os.environ.get("GITHUB_MODELS_API_KEY") or "").strip():
        os.environ["GEMINI_API_KEY"] = ""
        os.environ["OPENAI_API_KEY"] = ""
        os.environ["OPENROUTER_API_KEY"] = ""
        os.environ["AI_PROVIDER_ORDER"] = "extra,gemini,openai"
    elif kid == "local" and _is_ollama_ready():
        os.environ["GEMINI_API_KEY"] = ""
        os.environ["OPENAI_API_KEY"] = ""
        os.environ["OPENROUTER_API_KEY"] = ""
        os.environ["GITHUB_MODELS_API_KEY"] = ""
        os.environ["AI_PROVIDER_ORDER"] = "extra"
    return prev

def _restore_key_env(prev):
    for k, v in (prev or {}).items():
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = v


def _direct_provider_reply(prompt_text, kid):
    _load_env_4keys()
    kid = (kid or "gemini").strip().lower()
    sys_msg = "คุณคือผู้ช่วย AI ส่วนตัวของป๋า ตอบสั้น กระชับ ชัดเจน เป็นภาษาไทย"
    ua = "Mozilla/5.0 (Linux; Android 15) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36"

    def _oai_chat(base_url, api_key, model, extra_headers=None):
        if not api_key:
            return None
        url = base_url.rstrip("/") + "/chat/completions"
        payload = json.dumps({
            "model": model,
            "messages": [{"role": "system", "content": sys_msg}, {"role": "user", "content": prompt_text}],
            "temperature": 0.4
        }).encode("utf-8")
        hdrs = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": ua,
            "Authorization": f"Bearer {api_key}",
        }
        if extra_headers:
            hdrs.update(extra_headers)
        req = urllib.request.Request(url, data=payload, headers=hdrs, method="POST")
        with urllib.request.urlopen(req, timeout=25) as r:
            raw = r.read().decode("utf-8", errors="ignore").strip()
            if not raw:
                return None
            try:
                d = json.loads(raw)
                return (d.get("choices") or [{}])[0].get("message", {}).get("content", "").strip()
            except Exception:
                return raw

    try:
        if kid == "local":
            if not _is_ollama_ready():
                return "[LOCAL / OLLAMA] ยังไม่ได้เปิด ollama serve ที่พอร์ต 11434 ค่ะป๋า"
            payload = json.dumps({
                "model": "qwen2.5:0.5b",
                "messages": [{"role": "system", "content": sys_msg}, {"role": "user", "content": prompt_text}],
                "stream": False
            }).encode("utf-8")
            req = urllib.request.Request("http://127.0.0.1:11434/api/chat", data=payload, headers={"Content-Type": "application/json", "User-Agent": ua}, method="POST")
            with urllib.request.urlopen(req, timeout=30) as r:
                d = json.loads(r.read().decode("utf-8"))
                out = ((d.get("message") or {}).get("content") or "").strip()
                return f"[LOCAL qwen2.5:0.5b] {out}" if out else "[LOCAL qwen2.5:0.5b] ตอบกลับค่าว่างค่ะ"

        if kid == "groq":
            k = (os.environ.get("OPENAI_API_KEY") or "").strip()
            base = (os.environ.get("OPENAI_BASE_URL") or "https://api.groq.com/openai/v1").strip()
            mods = [
                (os.environ.get("OPENAI_MODEL") or "").strip(),
                "llama-3.3-70b-versatile",
                "llama-3.1-8b-instant",
            ]
            last_err = None
            for mod in [m for m in mods if m]:
                try:
                    out = _oai_chat(base, k, mod)
                    if out:
                        return f"[GROQ {mod}] {out}"
                except urllib.error.HTTPError as e:
                    last_err = f"[GROQ HTTP {e.code}] {e.read().decode('utf-8', errors='ignore')[:180]}"
                except Exception as e:
                    last_err = f"[GROQ {mod}] {e}"
            return last_err or "[GROQ] ไม่ได้คำตอบค่ะ"

        if kid == "openrouter":
            k = (os.environ.get("OPENROUTER_API_KEY") or "").strip()
            base = (os.environ.get("OPENROUTER_BASE_URL") or "https://openrouter.ai/api/v1").strip()
            models = [(os.environ.get("OPENROUTER_MODEL") or "").strip()] + [m.strip() for m in (os.environ.get("OPENROUTER_FALLBACK_MODELS") or "").split(",") if m.strip()]
            for mod in [m for m in models if m]:
                try:
                    out = _oai_chat(base, k, mod, {"HTTP-Referer": "http://127.0.0.1:18890", "X-Title": "TermuxBot"})
                    if out:
                        return f"[OPENROUTER {mod}] {out}"
                except Exception:
                    continue
            return "[OPENROUTER] โมเดลที่ตั้งไว้ไม่ตอบกลับค่ะ"

        if kid == "github":
            k = (os.environ.get("GITHUB_MODELS_API_KEY") or "").strip()
            base = (os.environ.get("GITHUB_MODELS_BASE_URL") or "https://models.github.ai/inference").strip()
            mods = [
                (os.environ.get("GITHUB_MODELS_MODEL") or "").strip(),
                "gpt-4o-mini",
                "Meta-Llama-3.1-8B-Instruct",
            ]
            last_err = None
            for mod in [m for m in mods if m]:
                try:
                    out = _oai_chat(base, k, mod, {"X-GitHub-Api-Version": "2022-11-28"})
                    if out:
                        return f"[GITHUB {mod}] {out}"
                except urllib.error.HTTPError as e:
                    body = e.read().decode("utf-8", errors="ignore")[:180]
                    last_err = f"[GITHUB HTTP {e.code}] {body or 'empty body'}"
                except Exception as e:
                    last_err = f"[GITHUB {mod}] {e}"
            return last_err or "[GITHUB] ไม่ได้คำตอบค่ะ"

        k = (os.environ.get("GEMINI_API_KEY") or "").strip()
        mod = (os.environ.get("GEMINI_MODEL") or "gemini-2.5-flash").strip()
        if k:
            for m in [mod, "gemini-2.5-flash", "gemini-2.0-flash"]:
                if not m:
                    continue
                try:
                    url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={k}"
                    payload = json.dumps({"contents": [{"parts": [{"text": f"{sys_msg}\n\n{prompt_text}"}]}]}).encode("utf-8")
                    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json", "User-Agent": ua}, method="POST")
                    with urllib.request.urlopen(req, timeout=25) as r:
                        d = json.loads(r.read().decode("utf-8"))
                        cands = d.get("candidates") or []
                        parts = ((cands[0].get("content") or {}).get("parts") or []) if cands else []
                        txt = (parts[0].get("text") or "").strip() if parts else ""
                        if txt:
                            return f"[GEMINI {m}] {txt}"
                except urllib.error.HTTPError as he:
                    if he.code == 404:
                        continue
                    err_b = he.read().decode("utf-8", errors="ignore")[:180]
                    return f"[GEMINI HTTP {he.code}] {err_b}"
    except urllib.error.HTTPError as e:
        return f"[{kid.upper()} HTTP {e.code}] {e.read().decode('utf-8', errors='ignore')[:180]}"
    except Exception as e:
        return f"[{kid.upper()} ERROR] {e}"
    return None

def _ask_real_bot(prompt_text, source="WebUI"):
    prompt_text = (prompt_text or "").strip()
    if not prompt_text:
        return "กรุณาพิมพ์ข้อความหรือกดไมค์พูดก่อนค่ะ"
    kid = _get_selected_4key()
    direct = _direct_provider_reply(prompt_text, kid)
    if direct:
        try:
            import bot_core
            if hasattr(bot_core, "append_chat"):
                bot_core.append_chat(prompt_text, str(direct), source_env=source)
        except Exception:
            pass
        return str(direct)
    return think_like_bot(prompt_text)


def _unified_girl_cli_reply(prompt_text):
    raw = (prompt_text or "").strip()
    if not raw:
        return "กรุณาพิมพ์ข้อความหรือกดไมค์พูดก่อนค่ะ"
    tl = (
        raw.lower()
        .replace("อุนหภูมิ", "อุณหภูมิ")
        .replace("โคด", "โค้ด")
        .replace("จำไรได้", "จำอะไรได้")
        .replace("ทำไรได้", "ทำอะไรได้")
    )
    try:
        import girl_cli_bot as gcb
        m = gcb.load_memory() if hasattr(gcb, "load_memory") else {}
        if not isinstance(m, dict):
            m = {}
        try:
            from quick_status import quick_status_reply
            _qs = quick_status_reply(tl, gcb.calculate_age_days(m.get("birth_date", "")) or 22)
            if _qs:
                return _qs
        except Exception:
            pass
        mem_snip = ""
        if any(k in tl for k in ["จำไรได้", "จำอะไรได้", "จำได้ไหม", "ความจำ", "จำได้บ้าง"]) and hasattr(gcb, "search_admin_bot_memory"):
            try:
                mem_snip = (gcb.search_admin_bot_memory(raw) or "").strip()
            except Exception:
                mem_snip = ""
        ans = gcb.generate_girl_response(raw, m) if hasattr(gcb, "generate_girl_response") else ""
        if ans and str(ans).strip():
            if mem_snip:
                return f"{str(ans).strip()}\n\n[ความจำที่ค้นพบ]\n{mem_snip}"
            return str(ans).strip()
    except Exception:
        pass
    return _ask_real_bot(raw, "WebUI")

@app.route('/api/ai-bridge', methods=['POST'])
def ai_bridge():
    data = request.get_json(silent=True) or {}
    user_prompt = (data.get('prompt') or data.get('message') or data.get('text') or '').strip()
    if not user_prompt:
        return jsonify({"status": "error", "reply": "กรุณาพิมพ์ข้อความหรือกดไมค์พูดก่อนค่ะ"}), 400
    real_reply = _ask_real_bot(user_prompt, 'WebUI')
    print(f"\n[Termux Log - ช่องที่ 1 Bot Core]\n{real_reply}\n")
    return jsonify({"status": "success", "reply": real_reply, "response": real_reply, "bridge_response": real_reply})

@app.route('/api/ai', methods=['POST'])
@app.route('/api/ai-control', methods=['POST'])
@app.route('/api/direct-ai', methods=['POST'])
@app.route('/api/chat', methods=['POST'])
@app.route('/api/bot', methods=['POST'])
def ai_control():
    data = request.get_json(silent=True) or {}
    prompt = data.get('prompt') or data.get('message') or data.get('command') or data.get('text') or ''
    real_reply = _ask_real_bot(prompt, 'WebUI')
    print(f"\n[Termux Log - ช่องที่ 2 บอทตัวน้อย]\n{real_reply}\n")
    return jsonify({"status": "success", "output": real_reply, "response": real_reply, "reply": real_reply})

@app.route('/api/workspace', methods=['POST'])
@app.route('/api/agent', methods=['POST'])
@app.route('/api/workspace-agent', methods=['POST'])
def workspace_agent():
    data = request.get_json(silent=True) or {}
    cmd = data.get('command') or data.get('prompt') or data.get('message') or data.get('text') or ''
    ws_reply = run_workspace_agent(cmd)
    print(f"\n[Termux Log - ช่องที่ 3 Workspace Agent]\n{ws_reply}\n")
    return jsonify({"status": "success", "response": ws_reply, "output": ws_reply, "reply": ws_reply})

@app.route('/api/shell', methods=['POST'])
def termux_shell():
    data = request.get_json(silent=True) or {}
    cmd = str(data.get('cmd') or '').strip()
    if not cmd:
        return jsonify({"status": "success", "output": ""})
    try:
        import girl_cli_bot as gcb
        if hasattr(gcb, "is_shell_command") and hasattr(gcb, "run_shell_cmd"):
            ok, real_cmd = gcb.is_shell_command(cmd)
            if ok and real_cmd:
                res = gcb.run_shell_cmd(real_cmd)
                return jsonify({"status": "success", "output": res})
            res = _ask_real_bot(cmd, 'WebUI')
            print(f"\n[Termux Log - Web CLI Bot]\n{res}\n")
            return jsonify({"status": "success", "output": res})
    except Exception:
        pass
    try:
        res = subprocess.check_output(cmd, shell=True, stderr=subprocess.STDOUT, text=True, timeout=8)
    except subprocess.CalledProcessError as e:
        if e.returncode == 127 and not cmd.startswith(("/", "./", "~")):
            res = _ask_real_bot(cmd, 'WebUI')
        else:
            out_txt = (e.output or "").strip()
            res = (out_txt + "\n" if out_txt else "") + f"Command '{cmd}' returned non-zero exit status {e.returncode}."
    except Exception as e:
        res = str(e)
    return jsonify({"status": "success", "output": res})
@app.route('/api/home-files', methods=['GET'])
def home_files():
    home_dir = os.path.expanduser('~')
    return jsonify({"status": "success", "path": home_dir, "files": os.listdir(home_dir)[:15]})

@app.route('/api/external-storage', methods=['GET'])
def external_storage():
    ext_path = '/storage/emulated/0/Dev/ai_girl_bot'
    return jsonify({"status": "success", "path": ext_path, "files": os.listdir(ext_path)})

def find_port(start=9510):
    for p in range(start, 9999):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(('127.0.0.1', p))
                return p
            except OSError:
                continue
    return start



KEY_4_SPECS = [
    ("gemini", "GEMINI", ["GEMINI_API_KEY"]),
    ("groq", "GROQ", ["OPENAI_API_KEY"]),
    ("openrouter", "OPENROUTER", ["OPENROUTER_API_KEY"]),
    ("github", "GITHUB", ["GITHUB_MODELS_API_KEY"]),
    ("local", "LOCAL", ["OLLAMA_LOCAL"]),
]

def _is_ollama_ready():
    try:
        with socket.create_connection(("127.0.0.1", 11434), timeout=0.35):
            return True
    except Exception:
        return False
ACTIVE_KEY_FILE = os.path.join(BOT_DIR, ".active_ai_key")

def _load_env_4keys():
    env_p = os.path.join(BOT_DIR, ".gemini_local.env")
    if os.path.exists(env_p):
        with open(env_p, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                s = line.strip()
                if s and not s.startswith("#") and "=" in s:
                    k, v = s.split("=", 1)
                    k = k.strip()
                    v = v.strip().strip('"').strip("'")
                    if k and not os.environ.get(k):
                        os.environ[k] = v

def _get_4keys_status():
    _load_env_4keys()
    items = []
    for kid, label, envs in KEY_4_SPECS:
        ready = _is_ollama_ready() if kid == "local" else any((os.environ.get(e) or "").strip() for e in envs)
        items.append({"id": kid, "label": label, "ready": bool(ready)})
    selected = ""
    if os.path.exists(ACTIVE_KEY_FILE):
        try:
            selected = open(ACTIVE_KEY_FILE, "r", encoding="utf-8").read().strip().lower()
        except Exception:
            selected = ""
    ready_ids = [x["id"] for x in items if x["ready"]]
    if selected not in [x["id"] for x in items]:
        selected = ready_ids[0] if ready_ids else "gemini"
    return {"selected": selected, "all_ready": len(ready_ids) == len(KEY_4_SPECS), "keys": items}

def _get_selected_4key():
    return _get_4keys_status().get("selected") or "gemini"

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
        with _ur.urlopen("http://127.0.0.1:11434/api/tags", timeout=1.5) as r:
            return r.status == 200
    except Exception:
        return False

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
    if target:
        if not cur:
            _sp.Popen(
                ["ollama", "serve"],
                stdout=_sp.DEVNULL,
                stderr=_sp.DEVNULL,
                start_new_session=True,
            )
            for _ in range(15):
                _tm.sleep(0.5)
                if _ollama_running():
                    break
    else:
        _sp.run(["pkill", "-f", "ollama serve"], check=False)
        for _ in range(10):
            _tm.sleep(0.3)
            if not _ollama_running():
                break
    return jsonify({"ok": True, "running": _ollama_running()})

if __name__ == '__main__':
    preferred = 18890
    port = 18890
    debug_on = str(os.environ.get('BOT_DEBUG', '1')).strip().lower() in ('1', 'true', 'yes', 'on')
    print(f"🚀 Ai_girl_bot Web พร้อมใช้งานที่: http://127.0.0.1:{port} (debug={debug_on})")
    app.run(host='0.0.0.0', port=port, debug=debug_on, use_reloader=False)