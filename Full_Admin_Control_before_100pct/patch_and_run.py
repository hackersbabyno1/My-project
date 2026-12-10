import os
import shutil

base_dir = "/storage/emulated/0/Dev/ai_workspace_ch3"
app_backup = f"{base_dir}/backups/app_backup_stable.py"
app_file = f"{base_dir}/app.py"
html_file = f"{base_dir}/templates/index.html"
html_backup = f"{base_dir}/backups/index_backup_stable.html"

# 1. คืนค่าจากไฟล์ต้นฉบับเสถียรเสมอ เพื่อไม่ให้โค้ดซ้อนทับ
shutil.copy2(app_backup, app_file)
shutil.copy2(html_backup, html_file)

# 2. เพิ่ม API โหลดดัชนี JSON และ API ส่งไฟล์รูปภาพจริงเข้า app.py
with open(app_file, "r", encoding="utf-8") as f:
    app_code = f.read()

vision_api_code = '''
@app.route("/api/vision_index", methods=["GET"])
def api_vision_index():
    import json
    json_path = "/storage/emulated/0/Dev/ai_workspace_ch3/vision_batch_index.json"
    if os.path.exists(json_path):
        with open(json_path, "r", encoding="utf-8") as jf:
            data = json.load(jf)
    else:
        data = []
    total_images = len(data)
    total_size_mb = round(sum(item.get("size_bytes", 0) for item in data) / (1024 * 1024), 2)
    return jsonify({"status": "success", "total_images": total_images, "total_size_mb": total_size_mb, "items": data})

@app.route("/api/vision_img", methods=["GET"])
def api_vision_img():
    from flask import send_file
    img_path = request.args.get("path", "")
    if img_path and os.path.isfile(img_path):
        return send_file(img_path)
    return ("Not Found", 404)

if __name__ == "__main__":'''

assert 'if __name__ == "__main__":' in app_code, "ไม่พบจุดเชื่อมต่อใน app.py"
app_code = app_code.replace('if __name__ == "__main__":', vision_api_code, 1)

with open(app_file, "w", encoding="utf-8") as f:
    f.write(app_code)

# 3. อัปเดตเฉพาะกล่อง card-7 เพิ่มปุ่มเลือกโฟลเดอร์ + แกลเลอรีรูปเล็ก + ขยายดูรูปใหญ่
with open(html_file, "r", encoding="utf-8") as f:
    html_code = f.read()

old_card_7 = '''    <!-- 7. Future Module -->
    <div class="card" id="card-7">
        <div class="card-header">
            <h3>7. Future Module (Standby)</h3>
            <button class="btn-collapse" onclick="toggleCard('card-7')">➖ ยุบ</button>
        </div>
        <div class="card-body">
            <div class="output" id="out-7">รอโปรเจกต์ต่อไป...</div>
        </div>
    </div>'''

new_card_7 = r'''    <!-- 7. Vision Batch & Index Dashboard -->
    <div class="card" id="card-7">
        <div class="card-header">
            <h3>7. Vision Batch & Index Dashboard</h3>
            <button class="btn-collapse" onclick="toggleCard('card-7')">➖ ยุบ</button>
        </div>
        <div class="card-body">
            <div style="display:flex; gap:8px; flex-wrap:wrap; margin-bottom:10px;">
                <div style="background:#0f172a; padding:8px 12px; border-radius:6px; border:1px solid #334155; flex:1; min-width:95px; font-size:12px;">
                    จำนวนรูปภาพ<br><b id="v-total-img" style="color:#34d399; font-size:15px;">กำลังโหลด...</b>
                </div>
                <div style="background:#0f172a; padding:8px 12px; border-radius:6px; border:1px solid #334155; flex:1; min-width:95px; font-size:12px;">
                    ขนาดพื้นที่รวม<br><b id="v-total-mb" style="color:#34d399; font-size:15px;">...</b>
                </div>
                <div style="background:#0f172a; padding:8px 12px; border-radius:6px; border:1px solid #334155; flex:1; min-width:105px; font-size:12px;">
                    โหมดแสดงผล<br>
                    <button id="vToggleModeBtn" onclick="toggleVisionMode()" style="margin-top:3px; background:#2563eb; color:#fff; border:none; padding:4px 8px; border-radius:4px; font-size:11px; cursor:pointer;">📋 สลับเป็นตาราง</button>
                </div>
            </div>

            <!-- ส่วนเลือกโฟลเดอร์ (ปุ่มกด + ดรอปดาวน์) -->
            <div style="background:#0f172a; border:1px solid #334155; border-radius:6px; padding:8px; margin-bottom:10px;">
                <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:6px; flex-wrap:wrap;">
                    <span style="font-size:12px; color:#94a3b8;">📂 เลือกโฟลเดอร์:</span>
                    <select id="vFolderSelect" onchange="selectVisionFolder(this.value)" style="flex:1; min-width:160px; padding:6px 8px; background:#1e293b; border:1px solid #475569; color:#f8fafc; border-radius:5px; font-size:12px;">
                        <option value="ALL">📁 ทั้งหมด (กำลังโหลด...)</option>
                    </select>
                </div>
                <div id="vFolderButtons" style="display:flex; gap:6px; overflow-x:auto; padding-bottom:4px; scrollbar-width:thin;"></div>
            </div>

            <input type="text" id="vSearchBox" placeholder="🔍 ค้นหาชื่อไฟล์หรือพาร์ทรูปภาพ..." oninput="filterVisionItems()" style="width:100%; padding:10px; background:#0f172a; border:1px solid #334155; color:#fff; border-radius:6px; margin-bottom:10px; box-sizing:border-box;">

            <!-- กล่องเลื่อนแสดงรูปภาพเล็กๆ (Thumbnail Grid) -->
            <div id="vScrollBox" onscroll="handleVisionScroll()" style="max-height:420px; overflow-y:auto; border:1px solid #334155; border-radius:6px; padding:8px; background:#0b1120;">
                <div id="vGridContainer" style="display:grid; grid-template-columns:repeat(auto-fill, minmax(78px, 1fr)); gap:6px;"></div>
                <div id="vTableContainer" style="display:none;">
                    <table style="width:100%; border-collapse:collapse; background:#1e1e1e; font-size:12px;">
                        <thead>
                            <tr style="position:sticky; top:0; background:#334155; color:#fff; z-index:1;">
                                <th style="padding:6px; border:1px solid #334155;">รูป</th>
                                <th style="padding:6px; border:1px solid #334155;">ชื่อไฟล์</th>
                                <th style="padding:6px; border:1px solid #334155;">ขนาด</th>
                                <th style="padding:6px; border:1px solid #334155;">Path</th>
                            </tr>
                        </thead>
                        <tbody id="vTableBody"></tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>

    <!-- หน้าต่างขยายดูรูปใหญ่เมื่อคลิกที่รูปเล็ก -->
    <div id="vImgModal" onclick="closeVisionModal()" style="display:none; position:fixed; inset:0; background:rgba(0,0,0,0.88); z-index:9999; align-items:center; justify-content:center; padding:15px;">
        <div onclick="event.stopPropagation()" style="background:#1e293b; border:1px solid #475569; border-radius:10px; max-width:95%; max-height:90%; padding:12px; text-align:center; color:#f8fafc;">
            <img id="vModalImg" src="" style="max-width:100%; max-height:65vh; border-radius:6px; object-fit:contain; background:#0f172a;">
            <div id="vModalTitle" style="margin-top:8px; font-weight:bold; font-size:14px; color:#38bdf8; word-break:break-all;"></div>
            <div id="vModalPath" style="margin-top:4px; font-size:11px; color:#94a3b8; word-break:break-all;"></div>
            <button onclick="closeVisionModal()" style="margin-top:10px; background:#ef4444; color:#fff; border:none; padding:8px 20px; border-radius:6px; font-size:13px; cursor:pointer;">✖ ปิดหน้าต่าง</button>
        </div>
    </div>

    <script>
        let visionAllItems = [];
        let visionFiltered = [];
        let visionRenderedCount = 0;
        let visionViewMode = 'grid';
        let selectedVisionFolder = 'ALL';
        const VISION_BATCH_SIZE = 90;

        function getFolderPath(fullPath) {
            if (!fullPath) return 'ไม่ระบุโฟลเดอร์';
            const idx = fullPath.lastIndexOf('/');
            return idx > 0 ? fullPath.substring(0, idx) : '/';
        }

        function getShortFolderName(folderPath) {
            const prefix = '/storage/emulated/0/';
            if (folderPath.startsWith(prefix)) {
                return folderPath.slice(prefix.length) || 'Internal Storage';
            }
            return folderPath;
        }

        function buildFolderControls() {
            const counts = {};
            visionAllItems.forEach(item => {
                const fp = getFolderPath(item.path);
                counts[fp] = (counts[fp] || 0) + 1;
            });

            const sortedFolders = Object.entries(counts).sort((a, b) => b[1] - a[1]);
            const btnBox = document.getElementById('vFolderButtons');
            const selBox = document.getElementById('vFolderSelect');

            btnBox.innerHTML = '';
            selBox.innerHTML = '';

            // ตัวเลือกทั้งหมด
            const allOpt = document.createElement('option');
            allOpt.value = 'ALL';
            allOpt.textContent = `📁 ทั้งหมด (${visionAllItems.length} รูป)`;
            selBox.appendChild(allOpt);

            const allBtn = document.createElement('button');
            allBtn.type = 'button';
            allBtn.dataset.folder = 'ALL';
            allBtn.textContent = `📁 ทั้งหมด (${visionAllItems.length})`;
            allBtn.onclick = () => selectVisionFolder('ALL');
            btnBox.appendChild(allBtn);

            sortedFolders.forEach(([fp, cnt]) => {
                const shortName = getShortFolderName(fp);

                const opt = document.createElement('option');
                opt.value = fp;
                opt.textContent = `📂 ${shortName} (${cnt})`;
                selBox.appendChild(opt);

                const btn = document.createElement('button');
                btn.type = 'button';
                btn.dataset.folder = fp;
                btn.title = fp;
                btn.textContent = `📂 ${shortName} (${cnt})`;
                btn.onclick = () => selectVisionFolder(fp);
                btnBox.appendChild(btn);
            });

            updateFolderButtonStyles();
        }

        function updateFolderButtonStyles() {
            const buttons = document.querySelectorAll('#vFolderButtons button');
            buttons.forEach(btn => {
                const isActive = btn.dataset.folder === selectedVisionFolder;
                btn.style.cssText = isActive
                    ? 'white-space:nowrap; background:#2563eb; color:#fff; border:1px solid #60a5fa; padding:5px 10px; border-radius:16px; font-size:11px; font-weight:bold; cursor:pointer; flex-shrink:0;'
                    : 'white-space:nowrap; background:#1e293b; color:#cbd5e1; border:1px solid #334155; padding:5px 10px; border-radius:16px; font-size:11px; cursor:pointer; flex-shrink:0;';
            });
            document.getElementById('vFolderSelect').value = selectedVisionFolder;
        }

        function selectVisionFolder(folder) {
            selectedVisionFolder = folder;
            updateFolderButtonStyles();
            filterVisionItems();
        }

        function imgFallback(el) {
            el.onerror = null;
            el.style.background = '#1e293b';
            el.alt = 'ไม่พบไฟล์';
        }

        function openVisionModal(idx) {
            const item = visionFiltered[idx];
            if (!item) return;
            document.getElementById('vModalImg').src = '/api/vision_img?path=' + encodeURIComponent(item.path);
            document.getElementById('vModalTitle').innerText = `#${item.id} - ${item.filename} (${item.size_bytes} Bytes)`;
            document.getElementById('vModalPath').innerText = item.path;
            document.getElementById('vImgModal').style.display = 'flex';
        }

        function closeVisionModal() {
            document.getElementById('vImgModal').style.display = 'none';
            document.getElementById('vModalImg').src = '';
        }

        function toggleVisionMode() {
            const btn = document.getElementById('vToggleModeBtn');
            const grid = document.getElementById('vGridContainer');
            const tbl = document.getElementById('vTableContainer');
            if (visionViewMode === 'grid') {
                visionViewMode = 'table';
                grid.style.display = 'none';
                tbl.style.display = 'block';
                btn.innerText = '🖼️ สลับเป็นรูปเล็ก';
            } else {
                visionViewMode = 'grid';
                tbl.style.display = 'none';
                grid.style.display = 'grid';
                btn.innerText = '📋 สลับเป็นตาราง';
            }
            resetAndRenderVision();
        }

        function appendVisionBatch() {
            if (visionRenderedCount >= visionFiltered.length) return;
            const nextSlice = visionFiltered.slice(visionRenderedCount, visionRenderedCount + VISION_BATCH_SIZE);
            const startIdx = visionRenderedCount;
            visionRenderedCount += nextSlice.length;

            if (visionViewMode === 'grid') {
                const grid = document.getElementById('vGridContainer');
                const html = nextSlice.map((item, i) => {
                    const realIdx = startIdx + i;
                    const src = '/api/vision_img?path=' + encodeURIComponent(item.path);
                    return `
                        <div onclick="openVisionModal(${realIdx})" style="background:#1e293b; border:1px solid #334155; border-radius:6px; padding:3px; cursor:pointer; overflow:hidden;">
                            <img src="${src}" loading="lazy" onerror="imgFallback(this)" style="width:100%; height:72px; object-fit:cover; border-radius:4px; display:block; background:#0f172a;">
                            <div style="font-size:10px; color:#cbd5e1; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; margin-top:3px; text-align:center;">${item.filename}</div>
                        </div>
                    `;
                }).join('');
                grid.insertAdjacentHTML('beforeend', html);
            } else {
                const tbody = document.getElementById('vTableBody');
                const html = nextSlice.map((item, i) => {
                    const realIdx = startIdx + i;
                    const src = '/api/vision_img?path=' + encodeURIComponent(item.path);
                    return `
                        <tr onclick="openVisionModal(${realIdx})" style="cursor:pointer;">
                            <td style="padding:4px; border:1px solid #333; width:46px;"><img src="${src}" loading="lazy" onerror="imgFallback(this)" style="width:42px; height:42px; object-fit:cover; border-radius:4px; display:block;"></td>
                            <td style="padding:6px; border:1px solid #333; color:#e0e0e0; word-break:break-all;">${item.filename}</td>
                            <td style="padding:6px; border:1px solid #333; color:#e0e0e0;">${item.size_bytes}</td>
                            <td style="padding:6px; border:1px solid #333; color:#80cbc4; word-break:break-all;">${item.path}</td>
                        </tr>
                    `;
                }).join('');
                tbody.insertAdjacentHTML('beforeend', html);
            }
        }

        function resetAndRenderVision() {
            visionRenderedCount = 0;
            document.getElementById('vGridContainer').innerHTML = '';
            document.getElementById('vTableBody').innerHTML = '';
            document.getElementById('vScrollBox').scrollTop = 0;
            if (!visionFiltered.length) {
                document.getElementById('vGridContainer').innerHTML = '<div style="grid-column:1/-1; text-align:center; padding:15px; color:#94a3b8;">ไม่พบรูปภาพในโฟลเดอร์นี้</div>';
                document.getElementById('vTableBody').innerHTML = '<tr><td colspan="4" style="text-align:center; padding:12px; color:#94a3b8;">ไม่พบรูปภาพในโฟลเดอร์นี้</td></tr>';
                return;
            }
            appendVisionBatch();
        }

        function handleVisionScroll() {
            const box = document.getElementById('vScrollBox');
            if (box.scrollTop + box.clientHeight >= box.scrollHeight - 120) {
                appendVisionBatch();
            }
        }

        function filterVisionItems() {
            const q = document.getElementById('vSearchBox').value.toLowerCase();
            visionFiltered = visionAllItems.filter(item => {
                const matchFolder = (selectedVisionFolder === 'ALL') || (getFolderPath(item.path) === selectedVisionFolder);
                if (!matchFolder) return false;
                if (!q) return true;
                return (item.filename && item.filename.toLowerCase().includes(q)) ||
                       (item.path && item.path.toLowerCase().includes(q));
            });

            const filteredBytes = visionFiltered.reduce((sum, item) => sum + (item.size_bytes || 0), 0);
            const filteredMb = (filteredBytes / (1024 * 1024)).toFixed(2);
            document.getElementById('v-total-img').innerText = visionFiltered.length + ' รูป';
            document.getElementById('v-total-mb').innerText = filteredMb + ' MB';

            resetAndRenderVision();
        }

        fetch('/api/vision_index')
            .then(r => r.json())
            .then(res => {
                visionAllItems = res.items || [];
                visionFiltered = visionAllItems;
                document.getElementById('v-total-img').innerText = res.total_images + ' รูป';
                document.getElementById('v-total-mb').innerText = res.total_size_mb + ' MB';
                buildFolderControls();
                resetAndRenderVision();
            })
            .catch(() => {
                document.getElementById('vGridContainer').innerHTML = '<div style="grid-column:1/-1; color:#f87171; padding:12px;">โหลดข้อมูลรูปภาพไม่สำเร็จ</div>';
            });
    </script>'''

assert old_card_7 in html_code, "ไม่พบบล็อก card-7 ใน templates/index.html"
html_code = html_code.replace(old_card_7, new_card_7, 1)

with open(html_file, "w", encoding="utf-8") as f:
    f.write(html_code)

print("✅ เพิ่มปุ่มเลือกโฟลเดอร์ในฟังก์ชันที่ 7 สำเร็จ 100%!")
