b = "/storage/emulated/0/Dev/ai_workspace_ch3"
html = open(f"{b}/templates/index.html", encoding="utf-8").read()
old7 = '''    <!-- 7. Future Module -->
    <div class="card" id="card-7">
        <div class="card-header">
            <h3>7. Future Module (Standby)</h3>
            <button class="btn-collapse" onclick="toggleCard('card-7')">➖ ยุบ</button>
        </div>
        <div class="card-body">
            <div class="output" id="out-7">รอโปรเจกต์ต่อไป...</div>
        </div>
    </div>'''
new7 = '''    <div class="card" id="card-7">
        <div class="card-header">
            <h3>7. Vision Batch & Index Dashboard</h3>
            <button type="button" class="btn-collapse" onclick="toggleCard('card-7')">➖ ยุบ</button>
        </div>
        <div class="card-body">
            <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:8px;font-size:12px;">
                <div style="background:#0f172a;padding:8px;border-radius:6px;border:1px solid #334155;flex:1;">รูปภาพ<br><b id="v-cnt" style="color:#34d399;font-size:15px;">...</b></div>
                <div style="background:#0f172a;padding:8px;border-radius:6px;border:1px solid #334155;flex:1;">พื้นที่รวม<br><b id="v-mb" style="color:#34d399;font-size:15px;">...</b></div>
                <div style="background:#0f172a;padding:8px;border-radius:6px;border:1px solid #334155;flex:1;">มุมมอง<br><button type="button" id="vModeBtn" onclick="vToggleMode()" style="margin-top:2px;background:#2563eb;color:#fff;border:none;padding:4px 8px;border-radius:4px;font-size:11px;">📋 ตาราง</button></div>
            </div>
            <div style="background:#0f172a;border:1px solid #334155;border-radius:6px;padding:8px;margin-bottom:8px;">
                <select id="vDirSel" onchange="vPickDir(this.value)" style="width:100%;padding:6px;background:#1e293b;border:1px solid #475569;color:#fff;border-radius:5px;font-size:12px;margin-bottom:6px;"></select>
                <div id="vDirBtns" style="display:flex;gap:6px;overflow-x:auto;padding-bottom:2px;"></div>
            </div>
            <input type="text" id="vSearch" placeholder="🔍 ค้นหาชื่อไฟล์หรือพาร์ท..." oninput="vFilter()" style="width:100%;padding:8px;background:#0f172a;border:1px solid #334155;color:#fff;border-radius:6px;margin-bottom:8px;box-sizing:border-box;">
            <div id="vBox" onscroll="vScroll()" style="max-height:400px;overflow-y:auto;border:1px solid #334155;border-radius:6px;padding:6px;background:#0b1120;">
                <div id="vGrid" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(76px,1fr));gap:6px;"></div>
                <table id="vTbl" style="display:none;width:100%;border-collapse:collapse;font-size:12px;">
                    <thead><tr style="background:#334155;color:#fff;"><th style="padding:5px;">รูป</th><th style="padding:5px;">ชื่อไฟล์</th><th style="padding:5px;">ขนาด</th></tr></thead>
                    <tbody id="vTbody"></tbody>
                </table>
            </div>
        </div>
    </div>
    <div id="vModal" onclick="vClose(event)" style="display:none;position:fixed;inset:0;background:rgba(0,0,0,.88);z-index:99999;align-items:center;justify-content:center;padding:15px;">
        <div onclick="event.stopPropagation()" style="background:#1e293b;border:1px solid #475569;border-radius:10px;max-width:95%;padding:12px;text-align:center;color:#fff;">
            <img id="vMImg" style="max-width:100%;max-height:65vh;border-radius:6px;object-fit:contain;">
            <div id="vMTit" style="margin-top:8px;font-size:13px;color:#38bdf8;word-break:break-all;"></div>
            <div id="vMPath" style="margin-top:4px;font-size:11px;color:#94a3b8;word-break:break-all;"></div>
            <button type="button" onclick="vClose(event)" style="margin-top:10px;background:#ef4444;color:#fff;border:none;padding:8px 20px;border-radius:6px;font-size:13px;">✖ ปิดหน้าต่าง</button>
        </div>
    </div>
    <!--V7_JS-->'''
assert old7 in html
open(f"{b}/templates/index.html", "w", encoding="utf-8").write(html.replace(old7, new7, 1))
print("Step 2a OK")
