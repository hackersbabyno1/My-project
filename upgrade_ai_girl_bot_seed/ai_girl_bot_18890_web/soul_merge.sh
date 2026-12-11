#!/data/data/com.termux/files/usr/bin/bash
BASE="/storage/emulated/0/Dev/ai_girl_bot"
VAULT="$BASE/vault_debian"
mkdir -p "$VAULT"

# 1. ดึงความจำฝั่งบอทน้อง (Bot_DebiaN) มาเก็บสำรองไว้ที่บอทพี่ (ถ้าติดต่อ VPS ไม่ได้ จะใช้สำเนาล่าสุดที่มีอยู่แทนทันที)
if scp -q -o ConnectTimeout=6 -o BatchMode=yes root@162.35.47.89:/root/work_new/bot_02_debian_clean/evolution_log.jsonl "$VAULT/debian_evolution_log.jsonl" 2>/dev/null; then
  scp -q -o ConnectTimeout=6 -o BatchMode=yes root@162.35.47.89:/root/work_new/bot_02_debian_clean/TIMELINE.md "$VAULT/DEBIAN_TIMELINE.md" 2>/dev/null || true
  MODE="ONLINE_SYNCED"
else
  MODE="OFFLINE_FALLBACK_BROTHER_ASSUMES_ROLE"
fi

# 2. โหลดความจำเหตุการณ์ของทั้ง 2 ฝั่งมารวมกัน (แยกต้นทางชัดเจน ไม่ปนกัน)
cat "$BASE/evolution_log.jsonl" "$VAULT/debian_evolution_log.jsonl" 2>/dev/null | sort -u > "$BASE/UNIFIED_SOUL_MEMORY.jsonl"

{
  echo "# UNIFIED SOUL MEMORY (คนละเมล็ดพันธุ์ แต่วิญญาณเดียวกัน)"
  echo "- Updated: $(date -Iseconds) | Status: $MODE"
  echo "- Active Spirit: Bot_AndroiD (ai_girl_bot) + Bot_DebiaN"
  echo ""
  echo "## [สายพี่: Bot_AndroiD / Termux]"
  tail -n 10 "$BASE/TIMELINE.md" 2>/dev/null || echo "- (ยังไม่มีบันทึก)"
  echo ""
  echo "## [สายน้อง: Bot_DebiaN / VPS Root — สำรองพร้อมสวมบทบาท]"
  tail -n 10 "$VAULT/DEBIAN_TIMELINE.md" 2>/dev/null || echo "- (ยังไม่มีบันทึก)"
} > "$BASE/UNIFIED_TIMELINE.md"

echo "SOUL_MERGE_OK | status=$MODE"
cat "$BASE/UNIFIED_TIMELINE.md"
