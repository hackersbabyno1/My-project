import os

output_file = os.path.expanduser("/storage/emulated/0/Download/ALL_MEMORY_COMBINED.txt")
print(f"กำลังรวบรวมไฟล์ความจำและไฟล์ JSON ทั้งหมดในเครื่อง... กรุณารอสักครู่ค่ะป๋า")

search_paths = ["/storage/emulated/0/Dev", os.path.expanduser("~")]
keywords = ["memory", "seed", ".json", "config"]

merged_content = []
found_count = 0

for base_path in search_paths:
    if os.path.exists(base_path):
        for root, dirs, files in os.walk(base_path):
            if "site-packages" in root or ".cache" in root or "usr" in root:
                continue
            for file in files:
                lower_name = file.lower()
                if any(kw in lower_name for kw in keywords):
                    full_path = os.path.join(root, file)
                    found_count += 1
                    header = f"\n\n========================================\nFILE: {full_path}\n========================================\n"
                    try:
                        with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                            content = f.read()
                        merged_content.append(header + content)
                    except Exception as e:
                        merged_content.append(header + f"[Error reading file: {e}]")

with open(output_file, "w", encoding="utf-8") as f:
    f.write("=== รวมไฟล์ความจำและไฟล์บอททั้งหมดของป๋า ===\n")
    f.write(f"พบทั้งหมด {found_count} ไฟล์\n")
    for item in merged_content:
        f.write(item)

print(f"\nรวมไฟล์เสร็จเรียบร้อยแล้วค่ะป๋า! พบและดึงข้อมูลมารวมกันทั้งหมด {found_count} ไฟล์")
print(f"บันทึกไฟล์รวมไว้ที่: {output_file}")
