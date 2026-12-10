app_file = "/storage/emulated/0/Dev/ai_workspace_ch3/app.py"
with open(app_file, "r", encoding="utf-8") as f:
    code = f.read()

# เป้าหมายที่จะแทนที่เพื่อพ่น Log ออกหน้าจอ Termux
target_block = '''        process = subprocess.run(
            cmd, shell=True, capture_output=True, text=True,
            cwd=ADMIN_EXTERNAL_DIR if os.path.exists(ADMIN_EXTERNAL_DIR) else os.getcwd(),
            timeout=10
        )
        output = process.stdout if process.returncode == 0 else (process.stderr or process.stdout)'''

replacement_block = '''        print(f"\\n🌐 [WEB SHELL INCOMING] Command: {cmd}")
        process = subprocess.run(
            cmd, shell=True, capture_output=True, text=True,
            cwd=ADMIN_EXTERNAL_DIR if os.path.exists(ADMIN_EXTERNAL_DIR) else os.getcwd(),
            timeout=10
        )
        output = process.stdout if process.returncode == 0 else (process.stderr or process.stdout)
        print(f"💻 [WEB SHELL OUTPUT]:\\n{output}")'''

if target_block in code:
    code = code.replace(target_block, replacement_block, 1)
    with open(app_file, "w", encoding="utf-8") as f:
        f.write(code)
    print("✅ แพทช์ระบบ Mirror Log สำเร็จเรียบร้อย!")
else:
    print("❌ ไม่พบบล็อกเป้าหมายใน app.py")
