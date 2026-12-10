with open('app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
skip = False

for line in lines:
    if 'def option6():' in line or '/api/option6' in line:
        skip = True
        continue
    if skip:
        if line.strip().startswith('def ') or line.strip().startswith('@app.route'):
            skip = False
    if not skip:
        new_lines.append(line)

option6_code = '''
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
'''

inserted = False
final_lines = []
for line in new_lines:
    if 'HTML_TEMPLATE =' in line and not inserted:
        final_lines.append(option6_code + '\n')
        inserted = True
    final_lines.append(line)

if not inserted:
    final_lines.append(option6_code + '\n')

with open('app.py', 'w', encoding='utf-8') as f:
    f.writelines(final_lines)

print('✅ อัปเดตฟังก์ชันที่ 6 สำเร็จเรียบร้อยครับ!')
