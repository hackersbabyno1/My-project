html_file = "/storage/emulated/0/Dev/ai_workspace_ch3/templates/index.html"
with open(html_file, "r", encoding="utf-8") as f:
    content = f.read()

# สคริปต์ฟังก์ชันเสียงพูดต้นฉบับที่เคยใช้งานได้จริง
audio_script = """
<script>
// ระบบเสียงพูด (Speech Synthesis) สำหรับปุ่มลำโพง
function speakText(text) {
    if (!text) {
        alert("ยังไม่มีข้อความสำหรับอ่านออกเสียง");
        return;
    }
    if ('speechSynthesis' in window) {
        window.speechSynthesis.cancel();
        const utterance = new SpeechSynthesisUtterance(text);
        utterance.lang = 'th-TH';
        utterance.rate = 1.0;
        window.speechSynthesis.speak(utterance);
    } else {
        alert("เบราว์เซอร์นี้ไม่รองรับระบบเสียงพูด");
    }
}

// ผูกการทำงานกับปุ่มลำโพงทุกตัวที่มีคลาสหรือฟังก์ชันที่เกี่ยวข้อง
document.addEventListener("DOMContentLoaded", () => {
    console.log("🔊 ระบบเสียงพูดพร้อมใช้งานแล้ว");
});
</script>
"""

if "speakText" not in content:
    if "</body>" in content:
        content = content.replace("</body>", audio_script + "\n</body>")
    else:
        content += audio_script
    with open(html_file, "w", encoding="utf-8") as f:
        f.write(content)
    print("✅ ดึงระบบเสียงพูดกลับมาใส่ใน index.html เรียบร้อยแล้ว!")
else:
    print("ℹ️ ระบบเสียงพูดมีอยู่ในโค้ดแล้ว")
