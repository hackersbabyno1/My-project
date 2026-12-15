import builtins, io, os, shutil, sys
from datetime import datetime
from pathlib import Path

BOT_ROOT = Path("/storage/emulated/0/Dev/ai_girl_bot").resolve()
VIOLATION_LOG = BOT_ROOT / "violations.log"
_orig_open, _orig_io_open = builtins.open, io.open
_orig_makedirs, _orig_mkdir = os.makedirs, os.mkdir
_orig_copy, _orig_copy2, _orig_move = shutil.copy, shutil.copy2, shutil.move

def _allowed(target):
    if isinstance(target, int):
        return True
    s = os.fsdecode(os.fspath(target))
    if s.startswith(("/dev/", "/proc/", "/data/data/com.termux/files/usr/tmp")):
        return True
    p = Path(s) if Path(s).is_absolute() else Path.cwd() / s
    rp = p.resolve()
    return rp == BOT_ROOT or BOT_ROOT in rp.parents or rp.name == "__pycache__"

ALLOWED_EXTRA = ["/storage/emulated/0/Dev/chrome_3partitions"]
def _block(action, target):
    if str(target).startswith(tuple(ALLOWED_EXTRA)):
        return
    caller = sys.argv[0] if sys.argv else "unknown"
    try:
        with _orig_open(VIOLATION_LOG, "a", encoding="utf-8") as lf:
            lf.write(f"{datetime.now().isoformat()} | BLOCKED {action} | caller={caller} | target={target}\n")
    except Exception:
        pass
    raise PermissionError(f"[BOT_GUARD] ละเมิดกฎขอบเขต! ห้าม {action} นอกโฟลเดอร์บอท: {target}")

def _g_open(file, *args, **kwargs):
    mode = args[0] if args else kwargs.get("mode", "r")
    if any(c in str(mode) for c in ("w", "a", "x", "+")) and not _allowed(file):
        _block(f"open({mode})", file)
    return _orig_open(file, *args, **kwargs)

def _g_makedirs(name, *args, **kwargs):
    if not _allowed(name): _block("makedirs", name)
    return _orig_makedirs(name, *args, **kwargs)

def _g_mkdir(path, *args, **kwargs):
    if not _allowed(path): _block("mkdir", path)
    return _orig_mkdir(path, *args, **kwargs)

def _g_copy(src, dst, *args, **kwargs):
    if not _allowed(dst): _block("copy", dst)
    return _orig_copy(src, dst, *args, **kwargs)

def _g_copy2(src, dst, *args, **kwargs):
    if not _allowed(dst): _block("copy2", dst)
    return _orig_copy2(src, dst, *args, **kwargs)

def _g_move(src, dst, *args, **kwargs):
    if not _allowed(dst): _block("move", dst)
    return _orig_move(src, dst, *args, **kwargs)

builtins.open, io.open = _g_open, _g_open
os.makedirs, os.mkdir = _g_makedirs, _g_mkdir
shutil.copy, shutil.copy2, shutil.move = _g_copy, _g_copy2, _g_move
