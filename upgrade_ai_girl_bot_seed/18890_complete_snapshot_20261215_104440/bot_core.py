import glob
import os
import json
import time
import fcntl

def _safe_flock(fd, op):
    try:
        fcntl.flock(fd, op)
    except OSError:
        pass

import shutil
import datetime

DEV_BOT_DIR = "/storage/emulated/0/Dev/ai_girl_bot"
MASTER_DIR = DEV_BOT_DIR
ALLOWED_BOUNDARY = DEV_BOT_DIR
TEMP_DOWNLOAD_DIR = DEV_BOT_DIR
BASE_DIR = DEV_BOT_DIR
os.makedirs(BASE_DIR, exist_ok=True)
MEMORY_FILE = os.path.join(BASE_DIR, "memory.json")

def _extra_code_and_cmd_counts(base_dir):
    code_exts = (".py", ".sh", ".js", ".json", ".jsonl", ".md")
    text_exts = (".py", ".sh", ".js", ".json", ".jsonl", ".md", ".txt", ".log")
    code_files = 0
    total_chars = 0
    for root, dirs, files in os.walk(base_dir):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d != "__pycache__" and d != "good_backups"]
        for fn in files:
            if fn.startswith("."):
                continue
            fp = os.path.join(root, fn)
            if fn.endswith(code_exts):
                code_files += 1
            if fn.endswith(text_exts):
                try:
                    with open(fp, "r", encoding="utf-8", errors="ignore") as fh:
                        total_chars += len(fh.read())
                except OSError:
                    pass
    cmd_lines = 0
    for fp in glob.glob(os.path.join(base_dir, "termux_logs", "*.log")) + glob.glob(os.path.join(base_dir, "*.log")):
        try:
            with open(fp, "r", encoding="utf-8", errors="ignore") as fh:
                cmd_lines += sum(1 for ln in fh if ln.strip())
        except OSError:
            pass
    return total_chars + code_files, cmd_lines
LOCK_FILE = os.path.join(BASE_DIR, ".memory.lock")

BOT_NAME = "บอทตัวน้อย (ตัวเล็ก)"
BOT_BIRTHDAY = datetime.datetime(2026, 11, 11)
START_TIME = time.time()

def safe_file_access(file_path, mode="read"):
    abs_path = os.path.abspath(file_path)
    if abs_path.startswith(os.path.abspath(MASTER_DIR)):
        return True
    if mode in ["read", "search", "access"]:
        return abs_path == ALLOWED_BOUNDARY or abs_path.startswith(ALLOWED_BOUNDARY + os.sep)
    elif mode == "temp_download":
        return abs_path.startswith(TEMP_DOWNLOAD_DIR) or abs_path.startswith(ALLOWED_BOUNDARY + os.sep)
    return False

def get_health_status(source_env="Termux"):
    now = datetime.datetime.now()
    date_str = now.strftime("%d-%m-%Y")
    thai_year = str(now.year + 543)[-2:]
    formatted_date = f"{date_str}/{thai_year}"

    delta = now - BOT_BIRTHDAY
    age_days = max(1, delta.days + 1)
    uptime_sec = int(time.time() - START_TIME)

    # อ่านอุณหภูมิเครื่อง Android (ถ้าเข้าถึงได้)
    temp_c = "+25°C"
    for tz in ["/sys/class/thermal/thermal_zone0/temp", "/sys/class/thermal/thermal_zone1/temp"]:
        if os.path.isfile(tz):
            try:
                with open(tz, "r") as f:
                    val = float(f.read().strip())
                if val > 1000:
                    val /= 1000.0
                if 15.0 <= val <= 95.0:
                    temp_c = f"+{val:.1f}°C"
                    break
            except Exception:
                pass

    mem = load_memory()
    return {
        "status": "OK - Lungs, Heart & Liver working fine!",
        "bot_name": BOT_NAME,
        "source_env": source_env,
        "memory_file": MEMORY_FILE,
        "weather": temp_c,
        "date_info": formatted_date,
        "age_info": f"*{age_days} D*",
        "uptime_sec": uptime_sec,
        "stats": {
            "history_count": len(mem.get("history", [])),
            "code_files_count": len(mem.get("termux_code_files", [])) + _extra_code_and_cmd_counts(BASE_DIR)[0],
            "commands_count": len(mem.get("termux_commands", [])) + _extra_code_and_cmd_counts(BASE_DIR)[1],
            "chat_count": len(mem.get("chat_history", [])),
        }
    }

def load_memory():
    if not os.path.isfile(MEMORY_FILE):
        return {"user_name": "ป๋า", "birth_date": "2026-11-11", "chat_history": [], "history": []}
    with open(LOCK_FILE, "w") as lf:
        _safe_flock(lf, fcntl.LOCK_SH)
        try:
            with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        finally:
            _safe_flock(lf, fcntl.LOCK_UN)

def _auto_sync_memory_files(data, latest_entry=None, source_env="Termux"):
    try:
        if "_STATS_CACHE" in globals():
            _STATS_CACHE["ts"] = 0.0
    except Exception:
        pass
    entry = latest_entry
    if entry is None and isinstance(data, dict):
        ch = data.get("chat_history") or []
        if ch and isinstance(ch[-1], dict):
            entry = ch[-1]
    if isinstance(entry, dict):
        u_txt = str(entry.get("user", "")).strip()
        b_txt = str(entry.get("bot", "")).strip()
        t_txt = str(entry.get("time") or datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        e_txt = str(entry.get("env") or source_env)
        txt_file = os.path.join(BASE_DIR, "ALL_ADMIN_AND_BOT_MEMORY.txt")
        if u_txt and os.path.isfile(txt_file):
            try:
                line = f"[{t_txt}] [{e_txt}] ป๋า: {u_txt} | บอท: {b_txt}"
                with open(txt_file, "rb") as rf:
                    sz = rf.seek(0, os.SEEK_END)
                    rf.seek(max(0, sz - 4096))
                    tail = rf.read().decode("utf-8", errors="ignore")
                if line not in tail:
                    with open(txt_file, "a", encoding="utf-8") as af:
                        af.write("\n" + line + "\n")
            except Exception:
                pass
        if u_txt and b_txt:
            try:
                import threading as _th
                _th.Thread(target=_sync_vps_safe, args=(u_txt, b_txt, e_txt), daemon=True).start()
            except Exception:
                pass

def save_memory_unified(data, latest_entry=None, source_env="Termux"):
    if not isinstance(data, dict):
        return load_memory()
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOCK_FILE, "w") as lf:
        _safe_flock(lf, fcntl.LOCK_EX)
        try:
            data["last_updated"] = now_str
            data["total_memories"] = (
                len(data.get("history", []))
                + len(data.get("termux_code_files", []))
                + len(data.get("chat_history", []))
            )
            tmp_file = MEMORY_FILE + ".tmp"
            with open(tmp_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            os.replace(tmp_file, MEMORY_FILE)
        finally:
            _safe_flock(lf, fcntl.LOCK_UN)
    _auto_sync_memory_files(data, latest_entry=latest_entry, source_env=source_env)
    return data

def append_chat(user_msg, bot_reply, source_env="Termux"):
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOCK_FILE, "w") as lf:
        _safe_flock(lf, fcntl.LOCK_EX)
        try:
            if os.path.isfile(MEMORY_FILE):
                with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
            else:
                data = {"user_name": "ป๋า", "birth_date": "2026-11-11", "chat_history": []}
            entry = {
                "time": now_str,
                "env": source_env,
                "user": user_msg,
                "bot": bot_reply
            }
            data.setdefault("chat_history", []).append(entry)
            data["last_updated"] = now_str
            data["total_memories"] = (
                len(data.get("history", []))
                + len(data.get("termux_code_files", []))
                + len(data.get("chat_history", []))
            )
            tmp_file = MEMORY_FILE + ".tmp"
            with open(tmp_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            os.replace(tmp_file, MEMORY_FILE)
        finally:
            _safe_flock(lf, fcntl.LOCK_UN)
    _auto_sync_memory_files(data, latest_entry=entry, source_env=source_env)
    return data

def _load_local_gemini_env():
    env_fp = os.path.join(BASE_DIR, ".gemini_local.env")
    if os.path.isfile(env_fp):
        try:
            with open(env_fp, "r", encoding="utf-8", errors="ignore") as fh:
                for ln in fh:
                    ln = ln.strip()
                    if not ln or ln.startswith("#") or "=" not in ln:
                        continue
                    k, v = ln.split("=", 1)
                    k = k.strip()
                    v = v.strip().strip('"').strip("'")
                    if k and not os.environ.get(k):
                        os.environ[k] = v
        except OSError:
            pass


def scan_all_local_files(query="", max_read_bytes=None, max_matched_files=None):
    roots = ["/storage/emulated/0", os.path.expanduser("~"), BASE_DIR]
    seen_roots = []
    for r in roots:
        if r and os.path.isdir(r):
            ap = os.path.abspath(r)
            if not any(ap == sr or ap.startswith(sr + os.sep) for sr in seen_roots):
                seen_roots.append(ap)
    skip_dirs = {".git", "__pycache__"}
    total_files = 0
    total_bytes = 0
    matched_snippets = []
    matched_paths = []
    project_dirs = set()
    tokens = [t.lower() for t in (query or "").split() if len(t.strip()) >= 2]
    for r_abs in seen_roots:
        for cur_root, dirs, files in os.walk(r_abs):
            dirs[:] = [d for d in dirs if d not in skip_dirs]
            if cur_root.startswith("/storage/emulated/0/Dev/"):
                rel_dev = cur_root[len("/storage/emulated/0/Dev/"):].split(os.sep)[0]
                if rel_dev:
                    project_dirs.add(rel_dev)
            for fn in sorted(files):
                fp = os.path.join(cur_root, fn)
                try:
                    sz = os.path.getsize(fp)
                except Exception:
                    continue
                total_files += 1
                total_bytes += sz
                is_hit = any(tok in fn.lower() or tok in fp.lower() for tok in tokens)
                raw = None
                if not is_hit and tokens:
                    try:
                        with open(fp, "rb") as fb:
                            sample = fb.read(4096)
                        if b"\x00" not in sample:
                            raw = open(fp, encoding="utf-8", errors="ignore").read()
                            if any(tok in raw.lower() for tok in tokens):
                                is_hit = True
                    except Exception:
                        raw = None
                if is_hit:
                    if max_matched_files is None or len(matched_paths) < max_matched_files:
                        matched_paths.append(f"- {fp} ({sz:,} ไบต์)")
                    if max_matched_files is None or len(matched_snippets) < max_matched_files:
                        try:
                            if raw is None:
                                with open(fp, "rb") as fb:
                                    sample = fb.read(4096)
                                if b"\x00" not in sample:
                                    raw = open(fp, encoding="utf-8", errors="ignore").read()
                            if raw is not None:
                                snippet = raw if max_read_bytes is None else raw[:max_read_bytes]
                                matched_snippets.append(f"[ไฟล์: {fp} | {sz:,} ไบต์]\n{snippet}")
                        except Exception:
                            pass
    proj_txt = ", ".join(sorted(project_dirs)) if project_dirs else "ไม่มีโฟลเดอร์ย่อยใน Dev"
    summary = (
        f"สแกนเปิดเต็มเครื่อง: {total_files:,} ไฟล์ | รวม {total_bytes:,} ไบต์ (~{total_bytes/1_000_000:.2f} MB)\n"
        f"โปรเจกต์ทั้งหมดใน /storage/emulated/0/Dev: {proj_txt}\n"
        f"เจอไฟล์ที่ตรงคำค้นทั้งหมด: {len(matched_paths):,} ไฟล์"
    )
    if matched_paths:
        summary += "\nรายการไฟล์ที่ค้นพบทั้งหมด:\n" + "\n".join(matched_paths)
    return summary, matched_snippets

_STATS_CACHE = {"ts": 0.0, "val": None}
def _full_code_stats():
    import time as _tm
    now = _tm.time()
    if _STATS_CACHE["val"] and (now - _STATS_CACHE["ts"]) < 60:
        return _STATS_CACHE["val"]
    exts = {".py", ".sh", ".js", ".ts", ".html", ".css", ".json", ".jsonl", ".md", ".txt", ".yaml", ".yml", ".ini", ".cfg", ".env", ".sql"}
    skips = {".git", "__pycache__", "node_modules"}
    def _walk(root_dir):
        fc = lc = cc = 0
        if not os.path.isdir(root_dir):
            return 0, 0, 0
        for cur, dirs, files in os.walk(root_dir):
            dirs[:] = [d for d in dirs if d not in skips]
            for fn in files:
                if os.path.splitext(fn)[1].lower() not in exts:
                    continue
                fp = os.path.join(cur, fn)
                try:
                    with open(fp, "rb") as fb:
                        if b"\x00" in fb.read(2048):
                            continue
                    txt = open(fp, encoding="utf-8", errors="ignore").read()
                    fc += 1
                    lc += len(txt.splitlines())
                    cc += len(txt)
                except Exception:
                    pass
        return fc, lc, cc
    f1, l1, c1 = _walk(BASE_DIR)
    f2, l2, c2 = _walk("/storage/emulated/0/Dev")
    f3, l3, c3 = _walk(os.path.expanduser("~"))
    res = (f1, l1, c1, f2 + f3, l2 + l3, c2 + c3)
    _STATS_CACHE["ts"], _STATS_CACHE["val"] = now, res
    return res

def _try_gemini_reply(user_message, source_env):
    _load_local_gemini_env()
    key = (os.environ.get("GEMINI_API_KEY") or "").strip()
    mdl = (os.environ.get("GEMINI_MODEL") or "gemini-flash-lite-latest").strip()
    oai_key = (os.environ.get("OPENAI_API_KEY") or "").strip()
    oai_mdl = (os.environ.get("OPENAI_MODEL") or "gpt-4o-mini").strip()
    if not key:
        return "ยังไม่ได้ตั้งค่าคีย์เอไอในเครื่องค่ะป๋า ลองเช็กไฟล์ตั้งค่าคีย์ก่อนนะจ๊ะ"
    helper_path = os.path.join(BASE_DIR, "new_scripts", "gemini_helper_v1.py")
    if not os.path.isfile(helper_path):
        return "ไม่พบไฟล์ตัวช่วยเอไอในเครื่องค่ะป๋า"
    try:
        import importlib.util, re
        spec = importlib.util.spec_from_file_location("gemini_helper_v1", helper_path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        attached = []
        for fname in re.findall(r"[A-Za-z0-9_.-]+\.(?:py|sh|js|json|env|md|txt)", user_message):
            fp = os.path.join(BASE_DIR, fname)
            if os.path.isfile(fp):
                try:
                    with open(fp, "r", encoding="utf-8", errors="ignore") as fh:
                        attached.append("--- FILE: " + fname + " ---\n" + fh.read())
                except OSError:
                    pass
        mem_ctx = ""
        try:
            c_files, c_lines, c_chars, all_files, all_lines, all_chars = _full_code_stats()
            _m_json = os.path.join(BASE_DIR, "memory.json")
            _m_txt = os.path.join(BASE_DIR, "ALL_ADMIN_AND_BOT_MEMORY.txt")
            _m_soul = os.path.join(BASE_DIR, "UNIFIED_SOUL_MEMORY.jsonl")
            tot_bytes = sum(os.path.getsize(_p) for _p in (_m_json, _m_txt, _m_soul) if os.path.isfile(_p))
            mdata = json.load(open(_m_json, encoding="utf-8")) if os.path.isfile(_m_json) else {}
            recent = (mdata.get("chat_history") or [])
            notes = (mdata.get("notes") or [])
            code_items = (mdata.get("termux_code_files") or [])
            tot_items = len(recent) + len(notes) + len(code_items)
            mem_ctx = (
                f"\n\n[ฐานความจำกลางเดียวกัน] จำทั้งหมด {tot_items} รายการ | ขนาดรวม {tot_bytes:,} ไบต์ (~{tot_bytes/(1024*1024):.2f} MB) | "
                f"เฉพาะ ai_girl_bot {c_files} ไฟล์ | {c_lines:,} บรรทัด | {c_chars:,} ตัวอักษร (~{c_chars/1_000_000:.2f} ล้าน) | รวมทุกโปรเจกต์ในเครื่อง {all_files} ไฟล์ | {all_lines:,} บรรทัด | {all_chars:,} ตัวอักษร (~{all_chars/1_000_000:.2f} ล้านตัวอักษร)"
            )
            ql = user_message.lower()
            ql_toks = [t for t in ql.split() if len(t) >= 2]
            hits = []
            for item in recent[-25:]:
                if isinstance(item, dict):
                    hits.append(f"ป๋า: {item.get('user', '')} | บอท: {item.get('bot', '')}")
            if notes:
                hits.append("บันทึกเพิ่มเติม: " + " ; ".join(str(x) for x in notes[-20:]))
            if os.path.isfile(_m_txt) and ql_toks:
                for line in open(_m_txt, encoding="utf-8", errors="ignore"):
                    if any(t in line.lower() for t in ql_toks):
                        hits.append(line.strip()[:300])
                        if len(hits) >= 45:
                            break
            if hits:
                mem_ctx += "\n\nความจำที่เกี่ยวข้อง:\n" + "\n".join(hits)[:18000]
            if any(w in ql for w in ["หาไฟล์", "ค้นหา", "รูป", "ภาพ", "โปรเจกต์", ".py", ".sh", ".jpg", ".png", "โฟลเดอร์"]):
                _loc_sum, _loc_hits = scan_all_local_files(user_message, max_read_bytes=12000, max_matched_files=15)
                mem_ctx += "\n\n" + _loc_sum[:6000]
                if _loc_hits:
                    mem_ctx += "\n\n" + "\n\n".join(_loc_hits)[:16000]
        except Exception:
            pass
        sys_role = (
            f"คุณคือ {BOT_NAME} บน {source_env} "
            "ตอบโต้เป็นกันเอง ชัดเจน ตรงประเด็น และช่วยตรวจโค้ด แก้บั๊ก วางแผน หรือคุยทั่วไปได้ครบถ้วน "
            "ถ้ามีโค้ดหรือคำถามด้านเทคนิคให้ตอบให้ตรงจุดและใช้งานได้จริง"
        )
        ctx = ("\n\n" + "\n\n".join(attached)) if attached else ""
        prompt = sys_role + mem_ctx + "\n\nข้อความจากป๋า:\n" + user_message + ctx
        pref = (os.environ.get("SELECTED_AI_KEY") or "auto").strip().lower()
        out = None
        if pref == "local" and hasattr(mod, "ask_ollama_local"):
            out = mod.ask_ollama_local(prompt, timeout=90, max_tokens=2048)
        elif pref == "groq" and oai_key and hasattr(mod, "ask_openai_smart"):
            out = mod.ask_openai_smart(prompt, api_key=oai_key, model=oai_mdl, timeout=90, max_tokens=8192)
        elif pref in ("openrouter", "github") and hasattr(mod, "ask_extra_providers"):
            out = mod.ask_extra_providers(prompt, timeout=90, max_tokens=8192)
        elif pref == "gemini" and key:
            out = mod.ask_gemini_smart(prompt, api_key=key, model=mdl, timeout=90, max_tokens=8192, openai_api_key="", openai_model=oai_mdl, provider_order="gemini")
        else:
            if key:
                out = mod.ask_gemini_smart(prompt, api_key=key, model=mdl, timeout=90, max_tokens=8192, openai_api_key="", openai_model=oai_mdl, provider_order="gemini")
            if not (isinstance(out, dict) and out.get("ok") and (out.get("text") or "").strip()) and oai_key and hasattr(mod, "ask_openai_smart"):
                out = mod.ask_openai_smart(prompt, api_key=oai_key, model=oai_mdl, timeout=90, max_tokens=8192)
            if not (isinstance(out, dict) and out.get("ok") and (out.get("text") or "").strip()) and hasattr(mod, "ask_extra_providers"):
                out = mod.ask_extra_providers(prompt, timeout=90, max_tokens=8192)
            if not (isinstance(out, dict) and out.get("ok") and (out.get("text") or "").strip()) and hasattr(mod, "ask_ollama_local"):
                out = mod.ask_ollama_local(prompt, timeout=90, max_tokens=2048)
        if isinstance(out, dict):
            if out.get("ok") and isinstance(out.get("text"), str) and out["text"].strip():
                return out["text"].strip()
            err = out.get("error") or "ตอบกลับไม่สำเร็จ"
            c_files, c_lines, c_chars, all_files, all_lines, all_chars = _full_code_stats()
            _m_json = os.path.join(BASE_DIR, "memory.json")
            _m_txt = os.path.join(BASE_DIR, "ALL_ADMIN_AND_BOT_MEMORY.txt")
            _m_soul = os.path.join(BASE_DIR, "UNIFIED_SOUL_MEMORY.jsonl")
            tot_bytes = sum(os.path.getsize(_p) for _p in (_m_json, _m_txt, _m_soul) if os.path.isfile(_p))
            mdata = json.load(open(_m_json, encoding="utf-8")) if os.path.isfile(_m_json) else {}
            tot_items = len(mdata.get("chat_history") or []) + len(mdata.get("notes") or []) + len(mdata.get("termux_code_files") or [])
            return (
                f"ตอนนี้ฝั่งเอไอตอบช้าชั่วคราวค่ะป๋า ({err}) แต่หนูอ่านจากฐานความจำกลางเดียวกันได้ครบ:\n"
                f"- ความจำรวม {tot_items} รายการ ({tot_bytes:,} ไบต์ / ~{tot_bytes/(1024*1024):.2f} MB)\n"
                f"- เฉพาะ ai_girl_bot: {c_files} ไฟล์ | {c_lines:,} บรรทัด | {c_chars:,} ตัวอักษร (~{c_chars/1_000_000:.2f} ล้าน)\n- รวมทุกโปรเจกต์ในเครื่อง: {all_files} ไฟล์ | {all_lines:,} บรรทัด | {all_chars:,} ตัวอักษร (~{all_chars/1_000_000:.2f} ล้านตัวอักษร)"
            )
        if isinstance(out, str) and out.strip():
            return out.strip()
    except Exception as e:
        return f"เกิดข้อผิดพลาดระหว่างเรียกสมองเอไอค่ะป๋า: {str(e)[:120]}"
    return "ยังไม่ได้คำตอบจากสมองเอไอค่ะป๋า"

def _sync_vps_safe(user_message, bot_reply, source_env):
    _load_local_gemini_env()
    if (os.environ.get("VPS_SYNC_ENABLED") or "0").strip() not in ("1", "true", "yes"):
        return False
    url = (os.environ.get("VPS_SYNC_URL") or "").strip().rstrip("/")
    if not url:
        return False
    try:
        import json, urllib.request
        timeout_s = float((os.environ.get("VPS_SYNC_TIMEOUT") or "2").strip() or "2")
        payload = json.dumps({
            "env": f"{BOT_NAME}:{source_env}",
            "user": user_message,
            "bot": bot_reply,
        }).encode("utf-8")
        req = urllib.request.Request(
            url + "/sync",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            return 200 <= getattr(resp, "status", 200) < 300
    except Exception:
        return False

def generate_reply(user_message, source_env="Termux"):
    msg = (user_message or "").strip()
    if not msg:
        return "พิมอะไรหน่อยสิคะป๋า ตัวเล็กเหงานะคะ 🥺"
    ai_ans = _try_gemini_reply(msg, source_env)
    if ai_ans:
        append_chat(msg, ai_ans, source_env=source_env)
        return ai_ans

    if "สวัสดี" in msg or "ดีจ้า" in msg:
        reply = f"สวัสดีค่ะป๋า! {BOT_NAME} ({source_env}) เชื่อมความจำศูนย์กลางพร้อมรับคำสั่งแล้วค่ะ มีอะไรให้ตัวเล็กช่วยไหมคะ? ❤️"
    elif "สถานะ" in msg or "เช็ค" in msg or "สุขภาพ" in msg:
        h = get_health_status(source_env)
        st = h["stats"]
        reply = (
            f"เช็คตับไตไส้พุงแล้วค่ะป๋า ({source_env})! อายุ {h['age_info']} | "
            f"ความจำรวม {st['chat_count']} แชท, {st['history_count']+st['code_files_count']} โค้ด, {st['commands_count']} คำสั่ง ปอดหัวใจปกติค่ะ!"
        )
    elif "ความจำ" in msg or "จำได้ไหม" in msg:
        mem = load_memory()
        chats = mem.get("chat_history", [])
        last_topic = chats[-1].get("user", "-") if chats else "-"
        reply = f"จำได้หมดเลยค่ะป๋า! ในสมองกลางตอนนี้มีประวัติคุย {len(chats)} ครั้ง ล่าสุดป๋าคุยเรื่อง: {last_topic}"
    elif "รัก" in msg:
        reply = "หนูก็รักป๋าเหมือนกันค่ะ! คุยกับหนูบ่อยๆ นะคะ หนูจะได้โตไวๆ 💖✨"
    else:
        reply = f"[{source_env}] ตัวเล็กรับทราบและบันทึกลงความจำกลางแล้วค่ะป๋า: {msg}"

    append_chat(msg, reply, source_env=source_env)
    return reply
