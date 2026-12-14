from pathlib import Path

BOT_ROOT = Path("/storage/emulated/0/Dev/ai_girl_bot").resolve()
MAIN_MEMORY_FILE = BOT_ROOT / "memory.json"

def confine_path(target) -> Path:
    p = Path(target)
    if not p.is_absolute():
        p = BOT_ROOT / p
    resolved = p.resolve()
    try:
        resolved.relative_to(BOT_ROOT)
        return resolved
    except ValueError:
        return BOT_ROOT / p.name
