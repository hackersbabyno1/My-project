
MEM_TXT_FILE = "/storage/emulated/0/Dev/ai_girl_bot/ALL_ADMIN_AND_BOT_MEMORY.txt"
def search_admin_bot_memory(q_text, limit=8):
    import os, re
    if not os.path.exists(MEM_TXT_FILE):
        return ""
    ql = (q_text or "").strip().lower()
    recall_all = any(k in ql for k in ["จำไรได้", "จำอะไรได้", "จำได้ไหม", "ความจำมีอะไร", "จำได้บ้าง"])
    words = [w for w in re.findall(r"[\wก-๙]{2,}", ql) if w not in {"จำไรได้บ้าง", "จำอะไรได้บ้าง", "จำได้ไหม", "ความจำ", "บ้าง", "ไหม"}]
    out, seen = [], set()
    try:
        with open(MEM_TXT_FILE, "r", encoding="utf-8", errors="ignore") as mf:
            for line in mf:
                s = line.strip()
                if len(s) < 6:
                    continue
                low = s.lower()
                ok = (recall_all and any(k in low for k in ["ป๋า", "ธันยเทพ", "บอท", "ai_girl_bot", "termux", "vps", "162.35.47.89", "hackersbaby"])) or (bool(words) and any(w in low for w in words))
                if ok:
                    c = s[:220]
                    if c not in seen:
                        seen.add(c)
                        out.append("- " + c)
                        if len(out) >= limit:
                            break
    except Exception as e:
        return f"[อ่านความจำไม่สำเร็จ: {e}]"
    return "\n".join(out)

import os
import sys
import time
import json
import random
import urllib.request
from datetime import datetime

MEMORY_FILE = "/storage/emulated/0/Dev/ai_girl_bot/memory.json"

last_active_time = time.time()
was_sleeping = False

def load_memory():
    """ โหลดความทรงจำจากไฟล์ json เดียวเท่านั้น (ห้ามเขียนทับหากไฟล์เดิมมีอยู่) """
    try:
        import bot_core as _bc
        return _bc.load_memory()
    except Exception:
        pass
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            if os.path.getsize(MEMORY_FILE) > 0:
                return {"birth_date": "2026-11-11", "chat_history": [], "user_name": "ป๋า"}
    default_memory = {
        "birth_date": "2026-11-11",
        "chat_history": [],
        "user_name": "ป๋า"
    }
    if not os.path.exists(MEMORY_FILE):
        save_memory(default_memory)
    return default_memory

def save_memory(data):
    """ บันทึกความทรงจำลงไฟล์เดียวและซิงค์อัตโนมัติทันที """
    try:
        import bot_core as _bc
        _bc.save_memory_unified(data, source_env="Termux")
        return
    except Exception:
        pass
    try:
        tmp_f = MEMORY_FILE + ".tmp"
        with open(tmp_f, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp_f, MEMORY_FILE)
    except Exception:
        pass

def calculate_age_days(birth_date_str):
    """ คำนวณอายุวันแบบนับตามวันจริงอัตโนมัติ """
    try:
        birth_date = datetime.strptime(birth_date_str, '%Y-%m-%d')
        delta = datetime.now() - birth_date
        return max(1, delta.days + 1)
    except Exception:
        return 1

def get_realtime_weather():
    import json
    cache_p = "/storage/emulated/0/Dev/ai_girl_bot/.weather_cache.txt"
    try:
        req = urllib.request.Request("https://api.open-meteo.com/v1/forecast?latitude=20.28&longitude=99.88&current=temperature_2m,weather_code&timezone=Asia%2FBangkok", headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=6) as r:
            cur = json.loads(r.read().decode("utf-8")).get("current", {})
            t = round(float(cur["temperature_2m"]))
            wc = int(cur.get("weather_code", 0))
            icon = "☀️" if wc == 0 else ("⛅" if wc in (1,2) else ("☁️" if wc == 3 else ("🌫️" if wc in (45,48) else ("🌧️" if wc >= 51 and wc <= 82 else "🌩️"))))
            t_str = f"{t:+d}°C"
            open(cache_p, "w", encoding="utf-8").write(t_str)
            return f"\033{icon}{t_str}\033"
    except Exception:
        try:
            req = urllib.request.Request("https://wttr.in/Mae+Sai?format=%t", headers={"User-Agent": "curl/7.68.0"})
            with urllib.request.urlopen(req, timeout=6) as r:
                t_str = r.read().decode("utf-8").strip()
                if "°C" in t_str:
                    open(cache_p, "w", encoding="utf-8").write(t_str)
                    return f"\033☁️{t_str}\033"
        except Exception:
            pass
    return "\033[31m❌Off\033"

def get_age_status_text(days):
    c = "\033[33m" if globals().get("was_sleeping", False) else "\033"
    return f"{c}*{days} D*\033"

_TH_DAYS=["จ","อ","พ","พฤ","ศ","ส","อา"]
def format_custom_date(dt=None):
    import datetime as _dt
    d=dt or _dt.datetime.now()
    return f"{_TH_DAYS[d.weekday()]} {d.strftime('%d-%m-%y')}/{str(d.year+543)[-2:]}"

import subprocess

def run_shell_cmd(c):
    try:
        r=subprocess.run(c,shell=True,text=True,capture_output=True,timeout=30)
        o=((r.stdout or "")+(r.stderr or "")).strip()
        return o or f"(rc={r.returncode} ไม่มี output)"
    except Exception as e:
        return str(e)

def is_shell_command(t):
    t=(t or "").strip()
    if not t:
        return False,""
    if t.startswith("!"):
        c=t[1:].strip()
        return (bool(c),c)
    for pre in ("sh ","sh:","cmd ","cmd:"):
        if t.lower().startswith(pre):
            c=t[len(pre):].strip()
            return (bool(c),c)
    low=t.lower()
    if any(k in low for k in ["จำไรได้","จำอะไรได้","จำได้ไหม","ความจำ","จำได้บ้าง"]):
        return False,""
    parts=t.split()
    f=parts[0].lower()
    sc={"ls","ll","la","pwd","cd","cat","head","tail","grep","find","du","df","ps","whoami","uname","echo","mkdir","cp","mv","rm","python","python3","git","curl","ping","clear","kill","pkill","chmod","sed","awk","tar","unzip","zip","bash","sh","which","env","printenv","ss","systemctl","pgrep","node","npm","pm2","service","journalctl","top","htop","free","uptime","ip","wget","ssh"}
    if f in sc:
        return True,t
    if any(tok.startswith("-") and len(tok)>1 for tok in parts[1:]):
        return True,t
    if any(sym in t for sym in ["|","&&",">","<","$(","`"]) and any(k in low for k in ["/storage/","/data/","python","bash","grep","cat","ls","echo","curl","git"]):
        return True,t
    return False,""

def _stream_count(a,b):
    import shutil, sys, time
    step=1 if b>=a else -1
    vals=[str(x) for x in range(a,b+step,step)]
    cols, rows = shutil.get_terminal_size((80, 24))
    esc, nl = chr(27), chr(10)
    line = ""
    lines_out = 0
    for v in vals:
        cand = (line + " " + v).strip()
        if len(cand) > max(20, cols - 2):
            sys.stdout.write(esc + "" + line + esc + "" + nl)
            sys.stdout.flush()
            lines_out += 1
            line = v
            if lines_out >= max(5, rows - 3):
                time.sleep(0.02)
        else:
            line = cand
    if line:
        sys.stdout.write(esc + "" + line + esc + "" + nl)
        sys.stdout.flush()
    return f"นับ {a} ถึง {b} ครบแล้วค่ะป๋า!"

def generate_girl_response(u,m):
    global was_sleeping
    was_sleeping=False
    now=datetime.now(); h=now.hour; raw=u.strip()
    tl=raw.lower().replace("อุนหภูมิ","อุณหภูมิ").replace("โคด","โค้ด").replace("จำไรได้","จำอะไรได้").replace("ทำไรได้","ทำอะไรได้")
    _tc = list("กขฃคฅฆงจฉชซฌญฎฏฐฑฒณดตถทธนบปผฝพฟภมยรลวศษสหฬอฮ")
    _tv = ["อะ","อา","อิ","อี","อึ","อือ","อุ","อู","เอะ","เอ","แอะ","แอ","โอะ","โอ","เอาะ","ออ","เออะ","เออ","เอียะ","เอีย","เอือะ","เอือ","อัวะ","อัว","อำ","ไอ","ใอ","เอา","ฤ","ฤๅ","ฦ","ฦๅ"]
    _eu = [chr(i) for i in range(65, 91)]
    _el = [chr(i) for i in range(97, 123)]
    _dr = None
    if any(k in tl for k in ["พยัญชนะไทย","ก ไก่","ก-ฮ","44 ตัว"]):
        _dr = "ก-ฮ 44 ตัว: " + " ".join(_tc) + " ค่ะป๋า!"
    elif any(k in tl for k in ["สระไทย","สระ 32","32 ตัว"]):
        _dr = "สระ 32 รูป: " + " ".join(_tv) + " ค่ะป๋า!"
    elif "พิมพ์ใหญ่" in tl and not tl.startswith("สะกด"):
        _t = raw.replace("พิมพ์ใหญ่", "", 1).strip()
        _dr = (_t.upper() if _t else "พิมพ์ใหญ่ A-Z (26 ตัว): " + " ".join(_eu)) + " ค่ะป๋า!"
    elif "พิมพ์เล็ก" in tl and not tl.startswith("สะกด"):
        _t = raw.replace("พิมพ์เล็ก", "", 1).strip()
        _dr = (_t.lower() if _t else "พิมพ์เล็ก a-z (26 ตัว): " + " ".join(_el)) + " ค่ะป๋า!"
    elif any(k in tl for k in ["ภาษาอังกฤษ","a-z","a ถึง z","ตัวอักษรอังกฤษ","26 ตัว"]):
        _dr = "อังกฤษ 26 ตัว | พิมพ์ใหญ่ A-Z: " + " ".join(_eu) + " | พิมพ์เล็ก a-z: " + " ".join(_el) + " ค่ะป๋า!"
    elif tl.startswith("สะกด"):
        _w = raw[4:].strip()
        if not _w:
            _dr = "พิมพ์คำที่อยากให้หนูสะกดต่อท้ายได้เลยค่ะป๋า เช่น สะกด Termux"
        else:
            _out = []
            _tones = set("่้๊๋")
            for _ch in _w:
                if _ch in _tc: _out.append(f"{_ch}(พยัญชนะ)")
                elif _ch in _tones: _out.append(f"{_ch}(วรรณยุกต์)")
                elif _ch in _eu: _out.append(f"{_ch}(พิมพ์ใหญ่)")
                elif _ch in _el: _out.append(f"{_ch}(พิมพ์เล็ก)")
                elif _ch.strip(): _out.append(f"{_ch}(สระ)")
            _dr = f"สะกด '{_w}' ({len(_w)} ตัว): " + " - ".join(_out) + " ค่ะป๋า!"
    if _dr: return _dr
    if any(k in tl for k in ["เก่งจัง","เก่งมาก","เก่งจริงๆ","เก่งจริง ๆ"]): return "ขอบคุณค่ะป๋า! หนูจะตั้งใจเก่งขึ้นเรื่อย ๆ เพื่อป๋าเลยค่ะ"
    if "คิดถึง" in tl: return "หนูก็คิดถึงป๋าเหมือนกันค่ะ! อยู่ตรงนี้พร้อมคุยกับป๋าตลอดเลยนะ"
    if any(k in tl for k in ["พิมพ์เขียวกี่รูป","พิมพ์เขียวกี่ไฟล์","รูปพิมพ์เขียว"]):
        _imgs=sum(1 for _f in os.listdir(os.path.dirname(__file__)) if _f.lower().endswith((".png",".jpg",".jpeg")))
        return f"ในโฟลเดอร์บอทมีไฟล์รูปพิมพ์เขียว {_imgs} ไฟล์ค่ะป๋า!"
    if any(k in tl for k in ["ทำไรอยู่","ทำอะไรอยู่","ทำไร","ทำอะไร"]): return "อยู่หน้าจอ Termux รอรับคำสั่งและคุยกับป๋าอยู่ค่ะ!"
    if any(k in tl for k in ["รู้อะไรบ้าง","รู้อ่ะไรบ้าง","รู้ไรบ้าง","รู้ไร"]): return "หนูช่วยสะกดคำ นับเลข บวก-ลบ-คูณ-หาร เช็กความจำ และรันคำสั่งให้ป๋าได้ค่ะ!"
    hist=m.get("chat_history",[])
    hist.append({"time":now.strftime("%Y-%m-%d %H:%M"),"user":raw})
    m["chat_history"]=hist; save_memory(m)
    import re as _re
    _rng=_re.search(r"(\d+)\s*(?:-|_|ถึง|to)\s*(\d+)", tl)
    if ("นับ" in tl and _rng) or tl.startswith("นับเลข"):
        if _rng:
            a,b=int(_rng.group(1)),int(_rng.group(2))
        else:
            nums=[int(x) for x in _re.findall(r"\d+", tl)]
            a,b=(nums[0],nums[1]) if len(nums)>=2 else (1,10)
        step=1 if b>=a else -1
        if abs(b-a)>2000:
            return f"ช่วง {a} ถึง {b} มี {abs(b-a)+1} ตัวค่ะป๋า เริ่มที่ {a} จบที่ {b} ค่ะ!"
        return _stream_count(a,b)
    import re as _calc_re
    _expr_m=_calc_re.fullmatch(r"\s*([0-9.+\-*/() x×÷]+?)\s*(?:=|เท่าไหร่|คือเท่าไร)?\s*", tl)
    if _expr_m:
        _ex=_expr_m.group(1).replace("×","*").replace("x","*").replace("÷","/")
        if any(op in _ex for op in ["+","-","*","/"]) and _calc_re.fullmatch(r"[0-9.+\-*/() ]+", _ex):
            try:
                _val=eval(_ex,{"__builtins__":None},{})
                _out=int(_val) if isinstance(_val,float) and _val.is_integer() else round(_val,6)
                return f"{raw} = {_out:,} ค่ะป๋า!"
            except Exception:
                pass
    if any(k in tl for k in ["ทำอะไรได้","ช่วยอะไรได้"]):
        return "เช็คเวลา/วันที่/อุณหภูมิสด, ค้นความจำและสถานะระบบ, รันคำสั่ง Termux, นับเลข และคุยเล่นกับป๋าได้ค่ะ!"
    if any(k in tl for k in ["สถานะ","รวมสถานะ","เช็ค","สุขภาพ"]):
        try:
            import bot_core as _bc
            st=_bc.get_health_status("Termux")["stats"]
            return f"สุขภาพและสถานะพร้อมค่ะป๋า | แชท {st["chat_count"]} โค้ด/ประวัติ {st["history_count"]+st["code_files_count"]} คำสั่ง {st["commands_count"]}"
        except Exception:
            return f"สุขภาพพร้อมลุยค่ะป๋า | ประวัติคุย {len(hist)} ครั้ง"
    if any(k in tl for k in ["จำได้ไหม","ประวัติ","เคยคุย","ความจำ"]):
        import os as _os
        _ap="/storage/emulated/0/Dev/ai_girl_bot/ALL_ADMIN_AND_BOT_MEMORY.txt"
        _mp="/storage/emulated/0/Dev/ai_girl_bot/memory.json"
        _tot=(_os.path.getsize(_ap) if _os.path.exists(_ap) else 0)+(_os.path.getsize(_mp) if _os.path.exists(_mp) else 0)
        import bot_core as _bc
        _f1, _l1, _c1, _fa, _la, _ca = _bc._full_code_stats()
        _sp = "/storage/emulated/0/Dev/ai_girl_bot/UNIFIED_SOUL_MEMORY.jsonl"
        _tot += (_os.path.getsize(_sp) if _os.path.exists(_sp) else 0)
        return f"จำได้ครบจากฐานเดียวกันค่ะป๋า! บันทึกล่าสุด {len(hist)} ครั้ง | คลังความจำ {_tot:,} ไบต์ (~{_tot/(1024*1024):.2f} MB) | ai_girl_bot {_f1} ไฟล์ ({_l1:,} บรรทัด / {_c1:,} ตัวอักษร ~{_c1/1_000_000:.2f} ล้าน) | รวมทั้งเครื่อง {_fa} ไฟล์ ({_la:,} บรรทัด / {_ca:,} ตัวอักษร ~{_ca/1_000_000:.2f} ล้าน) ค่ะ"
    if any(k in tl for k in ["ทักทาย","สวัสดี","หวัดดี","ว่าไง","ดีจ้า"]):
        return ("สวัสดีตอนดึกค่ะป๋า! 🌙" if (h>=22 or h<5) else ("สวัสดีตอนค่ำค่ะป๋า! 🌆" if h>=18 else "สวัสดีค่ะป๋า! ✨"))
    if any(k in tl for k in ["เก่ง","สุดยอด","ดีมาก","แจ๋ว"]):
        return "ขอบคุณค่ะป๋า! หนูจะตั้งใจเก่งขึ้นเรื่อย ๆ เพื่อป๋าเลยค่ะ 💖"
    if "รัก" in tl:
        return "หนูก็รักป๋าเหมือนกันค่ะ! อยู่ข้างป๋าเสมอนะคะ 💖"
    try:
        import bot_core as _bc
        _bc.append_chat(raw, f"คุยกับป๋า: {raw}", source_env="Termux")
    except Exception:
        pass
    return f"รับทราบค่ะป๋า! บันทึก '{raw[:28]}' ไว้แล้ว มีอะไรให้หนูช่วยต่อไหมคะ?"


def _mem_size_text():
    _b=os.path.dirname(os.path.abspath(__file__))
    _tot=sum(os.path.getsize(os.path.join(_b,_n)) for _n in ("memory.json","ALL_ADMIN_AND_BOT_MEMORY.txt") if os.path.exists(os.path.join(_b,_n)))
    return f"{_tot/(1024*1024):.2f}MB" if _tot>=1024*1024 else f"{_tot/1024:.1f}KB"
def _rainbow_rand(txt):
    import random as _r
    _pal=[("255;75;90","255;155;45","255;225;55","70;225;125","60;195;255","135;125;255","235;100;225")]
    return "".join(f"[38;2;{_r.choice(_pal[0])}m{_c}" for _c in txt)+"[0m"
def render_ui(msg,m,clr=True):
    if clr:
        os.system("clear")
    w=get_realtime_weather()
    d=format_custom_date()
    days=calculate_age_days(m.get("birth_date",""))
    st=get_age_status_text(days)
    print(_rainbow_rand(f"{w} {d} {st} *M {_mem_size_text()}*"))
    print(f"👧 : {msg} 💖")
    print("-"*50)

def main():
    m=load_memory()
    msg="พร้อมคุยและรับคำสั่งแล้วค่ะป๋า!"
    first=True
    while True:
        try:
            render_ui(msg,m,first)
            first=False
            import sys as _sys; _sys.stdout.write("$ "); _sys.stdout.flush(); u=_sys.stdin.readline().rstrip("\r\n")
            tl=u.strip().lower().replace("อุนหภูมิ","อุณหภูมิ").replace("โคด","โค้ด").replace("จำไรได้","จำอะไรได้").replace("ทำไรได้","ทำอะไรได้")
            if tl in ["exit","quit"]:
                render_ui("หนูไปนอนก่อนน้า บ๊ายบายค่ะ! 💤",m,False)
                break
            if not u.strip():
                continue
            from quick_status import quick_status_reply; _qs=quick_status_reply(tl, calculate_age_days(m.get("birth_date","")) or 22)
            if _qs:
                msg=_qs; continue
            ok,cmd=is_shell_command(u)
            if ok:
                print("\n[CMD OUTPUT]\n"+run_shell_cmd(cmd)+"\n"+"-"*50)
                msg="รันคำสั่งเสร็จแล้วค่ะป๋า!"
                continue
            if any(k in tl for k in ["จำไรได้","จำอะไรได้","จำได้ไหม","ความจำ","จำได้บ้าง"]):
                mm=search_admin_bot_memory(u)
                if mm:
                    from quick_status import quick_status_reply; qs=quick_status_reply(tl, 22); print("\n"+(qs if qs else "[ความจำ]\n"+mm)+"\n"+"-"*50)
            msg=generate_girl_response(u,m)
            
        except (KeyboardInterrupt,EOFError):
            print("\n👧 : ฝันดีค่ะป๋า!")
            break

if __name__=="__main__":
    main()
