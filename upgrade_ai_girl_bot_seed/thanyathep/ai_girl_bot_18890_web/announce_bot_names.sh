#!/usr/bin/env bash
export BOT_SIBLING_ANDROID="Bot_AndroiD"
export BOT_SIBLING_DEBIAN="Bot_DebiaN"
export BOT_DISPLAY_ANDROID="บอท Android"
export BOT_DISPLAY_DEBIAN="บอท Debian"
export BOT_SIBLING_LEGACY="bot_02_debian"

if [[ $- == *i* ]]; then
  echo "📢 [ประกาศชื่อคู่หูถาวร] พี่: ${BOT_SIBLING_ANDROID} (${BOT_DISPLAY_ANDROID}) | น้อง: ${BOT_SIBLING_DEBIAN} (${BOT_DISPLAY_DEBIAN}) — จดทะเบียนชื่อใหม่แล้ว ห้ามเรียกชื่อเก่า!"
fi

check_bot_names() {
  local target="${1:-.}"
  echo "🔍 กำลังตรวจจับชื่อเก่าใน: $target"
  grep -rnE "bot_02_debian|BOT:15001" "$target" 2>/dev/null && echo "⚠️ พบชื่อเก่าค้างอยู่ กรุณาเปลี่ยนเป็น ${BOT_SIBLING_ANDROID} / ${BOT_SIBLING_DEBIAN}" || echo "✅ สะอาด! ใช้ชื่อใหม่เรียบร้อย"
}
PS1="${PS1//\[BOT:15001\]/\[${BOT_SIBLING_ANDROID:-Bot_AndroiD}\]}"
