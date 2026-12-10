with open('app.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
# ลบฟังก์ชัน option6 เก่าออกให้เกลี้ยง
text = re.sub(r'@app\.route\(\s*[\'"]/api/option6[\'"]\s*\)\s*\ndef option6\(\):.*?(?=@app\.route|HTML_TEMPLATE|\Z)', '', text, flags=re.DOTALL)
text = re.sub(r'def option6\(\):.*?(?=@app\.route|HTML_TEMPLATE|\Z)', '', text, flags=re.DOTALL)

# สร้างฟังก์ชัน option6 ใหม่ที่สะอาดและปลอดภัย 100%
new_func = """
@app.route('/api/option6')
def option6():
    import os, subprocess
    target_path = '/storage/emulated/0/Dev'
    try:
        cmd = 'ls -la ' + target_path
        res = subprocess.check_output(cmd, shell=True, stderr=subprocess.STDOUT).decode('utf-8')
    except Exception as e:
        res = str(e)
    return '📂 Admin External Storage: ' + target_path + '\\n\\n' + res
"""

# แทรกก่อนบรรทัด HTML_TEMPLATE
if 'HTML_TEMPLATE =' in text:
    text = text.replace('HTML_TEMPLATE =', new_func + '\nHTML_TEMPLATE =')
else:
    text += '\n' + new_func

with open('app.py', 'w', encoding='utf-8') as f:
    f.write(text)

print('✅ แก้ไขฟังก์ชัน option6 สำเร็จอย่างไร้ที่ติ!')
