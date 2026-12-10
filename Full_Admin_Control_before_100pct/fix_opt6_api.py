with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# สร้างฟังก์ชัน option6 ใหม่ที่คืนค่าเป็นข้อความธรรมดาแต่เคลียร์เรนเดอร์ได้ถูกต้อง หรือเช็กโครงสร้าง JS
old_code = '''@app.route(\'/api/option6\')
def option6():'''

# แทนที่ฟังก์ชัน option6 ให้สมบูรณ์
new_option6 = '''
@app.route(\'/api/option6\')
def option6():
    import os, subprocess
    target_path = \'/storage/emulated/0/Dev\'
    try:
        cmd = \'ls -la \' + target_path
        res = subprocess.check_output(cmd, shell=True, stderr=subprocess.STDOUT).decode(\'utf-8\')
    except Exception as e:
        res = str(e)
    return \'📂 Admin External Storage: \' + target_path + \'\\n\\n\' + res
'''

# ค้นหาและแทนที่ฟังก์ชันเดิม
import re
if 'def option6' in content:
    content = re.sub(r'def option6\(\):.*?(?=@app\.route|HTML_TEMPLATE|\Z)', new_option6, content, flags=re.DOTALL)
    with open('app.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print('✅ อัปเดต API option6 สำเร็จ!')
else:
    print('⚠️ ไม่พบฟังก์ชัน option6')
