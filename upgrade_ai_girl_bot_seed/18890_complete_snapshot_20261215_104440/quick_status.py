import datetime, json, os

DAYS_TH = ["จันทร์", "อังคาร", "พุธ", "พฤหัสบดี", "ศุกร์", "เสาร์", "อาทิตย์"]

def _read_temp():
    cp = "/storage/emulated/0/Dev/ai_girl_bot/.weather_cache.txt"
    if os.path.exists(cp):
        val = open(cp, encoding="utf-8", errors="ignore").read().strip()
        if val:
            return val
    return "ยังไม่ทราบอุณหภูมิ"

def _norm_q(s):
    x = (s or "").strip().lower()
    for a, b in [
        ("อุนหภูมิ", "อุณหภูมิ"),
        ("โคด", "โค้ด"),
        ("จำไรได้", "จำอะไรได้"),
        ("จำไีได้", "จำอะไรได้"),
        ("ทำไรได้", "ทำอะไรได้"),
    ]:
        x = x.replace(a, b)
    return x

def quick_status_reply(q, days=22):
    t = _norm_q(q)
    now = datetime.datetime.now()
    mp = "/storage/emulated/0/Dev/ai_girl_bot/memory.json"
    ap = "/storage/emulated/0/Dev/ai_girl_bot/ALL_ADMIN_AND_BOT_MEMORY.txt"
    sp = "/storage/emulated/0/Dev/ai_girl_bot/UNIFIED_SOUL_MEMORY.jsonl"

    mem_size = sum(os.path.getsize(p) for p in (mp, ap, sp) if os.path.exists(p))
    mem_items = 0
    if os.path.exists(mp):
        try:
            import bot_core as _bc
            d = _bc.load_memory()
        except Exception:
            try:
                d = json.load(open(mp, encoding="utf-8"))
            except Exception:
                d = {}
        if isinstance(d, dict):
            mem_items = sum(len(v) if isinstance(v, (list, dict)) else (1 if v else 0) for v in d.values())
        elif isinstance(d, list):
            mem_items = len(d)

    try:
        import bot_core as _bc
        f1, l1, c1, fa, la, ca = _bc._full_code_stats()
    except Exception:
        gp = "/storage/emulated/0/Dev/ai_girl_bot/girl_cli_bot.py"
        c1 = ca = len(open(gp, encoding="utf-8").read()) if os.path.exists(gp) else 0
        f1 = fa = 1
        l1 = la = 0

    temp = _read_temp()
    if any(k in t for k in ["กี่โมง", "เวลา", "วันนี้วันอะไร", "วันอะไร", "วันที่", "อากาศ", "อุณหภูมิ"]):
        return f"วัน{DAYS_TH[now.weekday()]}ที่ {now.strftime('%d-%m-%y')} เวลา {now.strftime('%H:%M:%S')} | อุณหภูมิ {temp} ค่ะป๋า"
    if "เกิดมาแล้วกี่วัน" in t or "กี่วัน" in t:
        return f"อยู่กับป๋ามา {days} วันแล้วค่ะ (วัน{DAYS_TH[now.weekday()]}ที่ {now.strftime('%d-%m-%y')} {now.strftime('%H:%M:%S')} | {temp})"
    if "โค้ด" in t and ("กี่ตัวอักษร" in t or "ตัวอักษร" in t or "กี่บรรทัด" in t):
        return (
            f"โค้ด ai_girl_bot {f1} ไฟล์ ({l1:,} บรรทัด / {c1:,} ตัวอักษร ~{c1/1_000_000:.2f} ล้าน) | "
            f"รวมทั้งเครื่อง {fa} ไฟล์ ({la:,} บรรทัด / {ca:,} ตัวอักษร ~{ca/1_000_000:.2f} ล้าน) | "
            f"ความจำ {mem_items:,} รายการ ({mem_size:,} ไบต์) ค่ะป๋า"
        )
    if "เพิ่มขึ้นเท่าไหร่" in t or "ความจำเพิ่ม" in t:
        return (
            f"ความจำรวม {mem_size:,} ไบต์ (~{mem_size/(1024*1024):.2f} MB / {mem_items:,} รายการ) | "
            f"โค้ดรวมทั้งเครื่อง {ca:,} ตัวอักษร (~{ca/1_000_000:.2f} ล้าน) ค่ะป๋า"
        )
    if any(k in t for k in ["จำอะไรได้", "จำได้ไหม", "จำได้บ้าง"]):
        return (
            f"จำ {mem_items:,} รายการ (รวม {mem_size:,} ไบต์ ~{mem_size/(1024*1024):.2f} MB) | "
            f"โค้ด ai_girl_bot {c1:,} ตัวอักษร (~{c1/1_000_000:.2f} ล้าน) / รวมทั้งเครื่อง {ca:,} ตัวอักษร (~{ca/1_000_000:.2f} ล้าน) | "
            f"วัน{DAYS_TH[now.weekday()]}ที่ {now.strftime('%d-%m-%y')} {now.strftime('%H:%M:%S')} | {temp} ค่ะป๋า"
        )
    return None
