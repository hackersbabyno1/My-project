import os

app_file = "/storage/emulated/0/Dev/ai_workspace_ch3/app.py"
with open(app_file, "r", encoding="utf-8") as f:
    code = f.read()

# ตรวจสอบและเพิ่ม print บันทึกคำสั่งออกหน้าจอ Termux ในส่วนของ Termux Shell
# โดยเราจะเพิ่มคำสั่งพิมพ์ลงไปใน API ที่รองรับการรันคำสั่ง
print("กำลังอัปเดตระบบ Mirror Log ออกหน้าจอ Termux...")
