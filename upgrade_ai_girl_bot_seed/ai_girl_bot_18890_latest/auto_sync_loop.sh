#!/data/data/com.termux/files/usr/bin/bash
BASE="/storage/emulated/0/Dev/ai_girl_bot"
cd "$BASE" || exit 1

while true; do
  if [ -x "$BASE/soul_merge.sh" ]; then
    bash "$BASE/soul_merge.sh" >/dev/null 2>&1 || true
  fi

  python3 - << 'PY' 2>/dev/null || true
import hashlib, json, os
from datetime import datetime

base = "/storage/emulated/0/Dev/ai_girl_bot"
mem_json = os.path.join(base, "memory.json")
mem_txt = os.path.join(base, "ALL_ADMIN_AND_BOT_MEMORY.txt")
out_status = os.path.join(base, "LIVE_MEMORY_STATUS.json")
seen_path = os.path.join(base, ".all_admin_seen_hashes.json")

SKIP_TOKENS = ("WEBBOARD_COMMAND_EVENT", "allow_url_include", "auto_prepend_file")

def is_noise(text: str) -> bool:
    return any(tok in text for tok in SKIP_TOKENS)

seen = set()
if os.path.exists(seen_path):
    try:
        loaded_seen = json.load(open(seen_path, encoding="utf-8"))
        if isinstance(loaded_seen, list):
            seen = set(str(x) for x in loaded_seen)
    except Exception:
        seen = set()

candidates = []
if os.path.exists(mem_json):
    try:
        data = json.load(open(mem_json, encoding="utf-8"))
        if isinstance(data, dict):
            for item in (data.get("notes") or []):
                if isinstance(item, dict):
                    txt = str(item.get("content") or item.get("text") or item.get("note") or "").strip()
                    ts = str(item.get("timestamp") or item.get("created_at") or "").strip()
                    if txt and not is_noise(txt):
                        candidates.append(f"[NOTE {ts}] {txt}")
                elif isinstance(item, str) and item.strip() and not is_noise(item):
                    candidates.append(f"[NOTE] {item.strip()}")
            for msg in (data.get("chat_history") or []):
                if isinstance(msg, dict):
                    role = str(msg.get("role") or msg.get("sender") or "msg").strip()
                    txt = str(msg.get("content") or msg.get("text") or msg.get("message") or "").strip()
                    ts = str(msg.get("timestamp") or msg.get("time") or "").strip()
                    if txt and not is_noise(txt):
                        candidates.append(f"[CHAT {ts} {role}] {txt}")
                elif isinstance(msg, str) and msg.strip() and not is_noise(msg):
                    candidates.append(f"[CHAT] {msg.strip()}")
    except Exception:
        pass

appended = 0
new_lines = []
for entry in candidates:
    h = hashlib.sha256(entry.encode("utf-8")).hexdigest()
    if h not in seen:
        seen.add(h)
        new_lines.append(entry)
        appended += 1

if new_lines:
    with open(mem_txt, "a", encoding="utf-8") as tf:
        if os.path.exists(mem_txt) and os.path.getsize(mem_txt) > 0:
            with open(mem_txt, "rb") as rf:
                rf.seek(-1, os.SEEK_END)
                if rf.read(1) != b"\n":
                    tf.write("\n")
        for line in new_lines:
            tf.write(line + "\n")
    with open(seen_path, "w", encoding="utf-8") as sf:
        json.dump(sorted(seen), sf, ensure_ascii=False)

info = {
    "updated_at": datetime.now().isoformat(timespec="seconds"),
    "base_dir": base,
    "memory_json_bytes": os.path.getsize(mem_json) if os.path.exists(mem_json) else 0,
    "all_admin_memory_bytes": os.path.getsize(mem_txt) if os.path.exists(mem_txt) else 0,
    "appended_in_cycle": appended,
    "tracked_unique_entries": len(seen),
}
try:
    if os.path.exists(mem_json):
        d = json.load(open(mem_json, encoding="utf-8"))
        if isinstance(d, dict):
            info["chat_history_len"] = len(d.get("chat_history") or [])
            info["last_updated_field"] = d.get("last_updated")
except Exception:
    pass

with open(out_status, "w", encoding="utf-8") as f:
    json.dump(info, f, ensure_ascii=False, indent=2)
PY

  sleep 30
done
