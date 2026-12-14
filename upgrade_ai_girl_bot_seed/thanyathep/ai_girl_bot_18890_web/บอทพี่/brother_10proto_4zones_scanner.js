const fs = require("fs");
const path = require("path");
const readline = require("readline");
const { execFileSync } = require("child_process");

const SD_ROOT = "/storage/3531-6530/Download/รอลบ";
const MEM_FILE = path.join(SD_ROOT, "memory_archive_452m.json");
const QUAR_DIR = path.join(SD_ROOT, "quarantine_ai_girl_bot");
const REPORT_FILE = "/storage/emulated/0/Dev/ai_girl_bot/บอทพี่/brother_scan_10proto_4zones_report.txt";

const KEYWORDS = /(sync_all_engines|HYSTERIA2|TUIC|WIREGUARD|โซนแอดมินอิสระ|โซนครอบครัว|โซนผู้ใช้งานทั่วไป|รีเฟรชคีย์|dynamic_ui\.js|bot_02_debian)/gi;

function walkFiles(dir, out = []) {
  if (!fs.existsSync(dir)) return out;
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) walkFiles(full, out);
    else out.push(full);
  }
  return out;
}

async function runBrotherScanner() {
  const results = [];
  let fileHits = 0;
  let memHits = 0;

  // 1. สแกนไฟล์ย่อยใน quarantine_ai_girl_bot
  for (const fp of walkFiles(QUAR_DIR)) {
    try {
      const txt = fs.readFileSync(fp, "utf8");
      const m = txt.match(KEYWORDS);
      if (m) {
        const uniq = [...new Set(m.map(s => s.toLowerCase()))];
        fileHits++;
        results.push(`[บอทพี่พบในไฟล์] ${fp}\n  คำสำคัญที่พบ: ${uniq.join(", ")} (ขนาด ${txt.length} bytes)\n`);
      }
    } catch (_) {}
  }

  // 2. สแกนไฟล์ memory_archive_452m.json แบบสตรีมทีละบรรทัด (ไม่กินแรม)
  if (fs.existsSync(MEM_FILE)) {
    const rl = readline.createInterface({
      input: fs.createReadStream(MEM_FILE, { encoding: "utf8" }),
      crlfDelay: Infinity
    });
    let lineNo = 0;
    for await (const line of rl) {
      lineNo++;
      const m = line.match(KEYWORDS);
      if (m) {
        const uniq = [...new Set(m.map(s => s.toLowerCase()))];
        if (uniq.length >= 2) {
          memHits++;
          const snippet = line.trim().slice(0, 1200) + (line.length > 1200 ? " ...[ตัดตอน]" : "");
          results.push(`[บอทพี่พบในความจำ บรรทัด #${lineNo}] คำสำคัญ: ${uniq.join(", ")}\n${snippet}\n${"-".repeat(60)}\n`);
        }
      }
    }
  }

  const header = [
    "============================================================",
    "รายงานจาก [บอทพี่]: ผลการค้นหาสคริปต์ 10 โปรโตคอล + 4 โซน",
    `เวลาตรวจเสร็จ: ${new Date().toLocaleString("th-TH")}`,
    `พบในไฟล์โฟลเดอร์: ${fileHits} ไฟล์ | พบในคลังความจำ: ${memHits} รายการ`,
    "============================================================\n\n"
  ].join("\n");

  fs.writeFileSync(REPORT_FILE, header + results.join("\n"), "utf8");

  const summary = `บอทพี่สแกนเสร็จแล้ว พบ ${fileHits + memHits} รายการ (ไฟล์ ${fileHits} / ความจำ ${memHits}) บันทึกที่ ${REPORT_FILE}`;
  console.log(summary);

  try {
    execFileSync("termux-notification", [
      "--id", "brother_10proto_scan",
      "--title", "🤖 บอทพี่รายงานผล: เจอข้อมูล 10 โปรโตคอลแล้ว!",
      "--content", summary,
      "--vibrate", "400,200,400",
      "--priority", "high"
    ]);
  } catch (_) {}
}

runBrotherScanner();
