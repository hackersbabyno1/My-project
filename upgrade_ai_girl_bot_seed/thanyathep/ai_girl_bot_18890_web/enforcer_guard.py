import shutil
from datetime import datetime
from pathlib import Path

BOT_ROOT = Path("/storage/emulated/0/Dev/ai_girl_bot").resolve()
QUARANTINE = BOT_ROOT / "_quarantine_violations" / datetime.now().strftime("%Y%m%d_%H%M%S")
ROGUE_TARGETS = [
    Path("/data/data/com.termux/files/home/work_new/ai_girl_bot"),
    Path("/data/data/com.termux/files/home/ai_girl_bot"),
    Path("/data/data/com.termux/files/home/memory.json"),
    Path("/storage/emulated/0/Dev/memory.json"),
    Path("/storage/emulated/0/Dev/บอทน้อง"),
    Path("/storage/emulated/0/Dev/บอทพี่"),
    Path("/storage/emulated/0/Dev/bot_persona_logic.js"),
    Path("/storage/emulated/0/Dev/brother_modules_trash_backup_2026-11-20T15-10-19-347Z"),
    Path("/storage/emulated/0/Dev/brother_upgrade_bundle_14"),
    Path("/storage/emulated/0/Dev/duo_runner.js"),
    Path("/storage/emulated/0/Dev/DO_NOT_MOVE_LOCKED.txt"),
    Path("/storage/emulated/0/Dev/Debien_AI"),
    Path("/storage/emulated/0/Dev/admin0"),
    Path("/storage/emulated/0/Dev/mem_backup"),
    Path("/storage/emulated/0/Dev/standby_bro_nong.sh"),
    Path("/storage/emulated/0/Dev/start_duo.sh"),
    Path("/storage/emulated/0/Dev/unified_memory.json"),
    Path("/storage/emulated/0/Dev/run_14_flow.py"),
    Path("/storage/emulated/0/Dev/brother_bot_session"),
]

moved = []
for target in ROGUE_TARGETS:
    if target.exists():
        QUARANTINE.mkdir(parents=True, exist_ok=True)
        dst = QUARANTINE / f"{target.parent.name}_{target.name}"
        shutil.move(str(target), str(dst))
        moved.append(f"{target} -> {dst}")

print(f"QUARANTINED_AND_REMOVED={len(moved)}")
for m in moved:
    print(" -", m)
