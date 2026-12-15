import shutil
import subprocess
import bot_core

tts_enabled = shutil.which("termux-tts-speak") is not None
stt_available = shutil.which("termux-speech-to-text") is not None

def speak_th(text):
    if not tts_enabled or not text:
        return
    try:
        clean = str(text).replace('"', " ").replace("'", " ")[:800]
        subprocess.run(["termux-tts-speak", "-l", "th", clean], timeout=25, check=False)
    except Exception:
        pass

def listen_th():
    if not stt_available:
        print("บอท: เครื่องนี้ไม่พบคำสั่ง termux-speech-to-text ค่ะ พิมพ์ข้อความแทนได้เลย")
        return ""
    try:
        res = subprocess.run(["termux-speech-to-text"], capture_output=True, text=True, timeout=30, check=False)
        return (res.stdout or "").strip()
    except Exception:
        return ""

bot_core._load_local_gemini_env()
print("=== โหมดคุยกับบอทในเครื่องพร้อมแล้วค่ะป๋า (พิมพ์ 'ออก' จบ | '/voice' พูดเสียง | '/tts' เปิด-ปิดเสียงตอบ) ===")
while True:
    try:
        msg = input("\nป๋า: ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nบอท: ปิดโหมดคุยแล้วค่ะป๋า พักผ่อนนะคะ!")
        break
    if not msg:
        continue
    low = msg.lower()
    if low in ("ออก", "exit", "quit", "bye", "จบ"):
        print("บอท: รับทราบค่ะป๋า ไว้เรียกใช้งานใหม่ได้ตลอดเลยนะจ๊ะ!")
        break
    if low == "/tts":
        tts_enabled = not tts_enabled
        print(f"บอท: เสียงพูดตอบกลับ {'เปิด' if tts_enabled else 'ปิด'} แล้วค่ะ")
        continue
    if low in ("/voice", "พูด", "ไมค์"):
        heard = listen_th()
        if not heard:
            print("บอท: ไม่ได้ยินเสียงพูดเลยค่ะ ลองใหม่อีกทีหรือพิมพ์มาได้เลย")
            continue
        print(f"ป๋า (เสียง): {heard}")
        msg = heard

    reply = bot_core._try_gemini_reply(msg, "Termux")
    print(f"\nบอท: {reply}")
    try:
        bot_core.append_chat(msg, reply, source_env="Termux")
    except Exception:
        pass
    speak_th(reply)
