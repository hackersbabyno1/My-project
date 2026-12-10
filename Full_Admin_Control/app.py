# -*- coding: utf-8 -*-
import subprocess
import os
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

HTML_TEMPLATE = '<!DOCTYPE html>\n<html lang="th">\n<head>\n    <meta charset="UTF-8">\n    <meta name="viewport" content="width=device-width, initial-scale=1.0">\n    <title>VAULT FULL CONTROL (10 Functions)</title>\n    <style>\n        :root {\n            --bg-color: #0f172a;\n            --card-bg: #1e293b;\n            --text-color: #f8fafc;\n            --text-muted: #94a3b8;\n            --accent-color: #38bdf8;\n            --border-color: #334155;\n            --btn-green: #22c55e;\n            --btn-green-hover: #16a34a;\n            --btn-red: #ef4444;\n            --btn-red-hover: #dc2626;\n            --btn-blue: #3b82f6;\n            --btn-blue-hover: #2563eb;\n            --btn-purple: #8b5cf6;\n            --btn-purple-hover: #7c3aed;\n        }\n        * { box-sizing: border-box; margin: 0; padding: 0; font-family: \'Segoe UI\', Tahoma, Geneva, Verdana, sans-serif; }\n        body { background-color: var(--bg-color); color: var(--text-color); padding: 12px; }\n        \n        h2 { text-align: center; color: var(--btn-green); font-size: 1.15rem; margin-bottom: 10px; }\n        .sub-header { text-align: center; margin-bottom: 15px; }\n        \n        .copy-box {\n            display: inline-flex;\n            gap: 8px;\n            background: var(--card-bg);\n            border: 1px solid var(--border-color);\n            padding: 6px 10px;\n            border-radius: 8px;\n            margin-top: 6px;\n        }\n        .copy-box input {\n            background: var(--bg-color);\n            border: 1px solid var(--border-color);\n            color: var(--accent-color);\n            padding: 4px 8px;\n            border-radius: 4px;\n            font-size: 0.85rem;\n            width: 170px;\n            text-align: center;\n        }\n        .copy-box button {\n            background-color: var(--accent-color);\n            color: var(--bg-color);\n            border: none;\n            padding: 4px 10px;\n            border-radius: 4px;\n            font-weight: 600;\n            cursor: pointer;\n            font-size: 0.85rem;\n        }\n\n        .dashboard-container {\n            display: flex;\n            flex-direction: column;\n            gap: 12px;\n            max-width: 800px;\n            margin: 0 auto;\n        }\n\n        .card {\n            background-color: var(--card-bg);\n            border: 1px solid var(--border-color);\n            border-radius: 10px;\n            padding: 12px;\n            box-shadow: 0 4px 6px rgba(0,0,0,0.3);\n        }\n\n        .card-header {\n            display: flex;\n            justify-content: space-between;\n            align-items: center;\n            border-bottom: 1px solid var(--border-color);\n            padding-bottom: 5px;\n            margin-bottom: 8px;\n        }\n\n        .card h3 {\n            margin: 0;\n            color: #fbbf24;\n            font-size: 0.95rem;\n        }\n\n        .card-body {\n            display: flex;\n            flex-direction: column;\n            gap: 8px;\n        }\n\n        .card.collapsed .card-body { display: none; }\n\n        input[type="text"] {\n            width: 100%;\n            background-color: var(--bg-color);\n            border: 1px solid var(--border-color);\n            border-radius: 6px;\n            color: var(--text-color);\n            padding: 8px;\n            font-size: 0.85rem;\n        }\n\n        .btn-group {\n            display: flex;\n            gap: 6px;\n            flex-wrap: wrap;\n        }\n\n        button {\n            border: none;\n            padding: 7px 10px;\n            border-radius: 6px;\n            cursor: pointer;\n            font-weight: bold;\n            font-size: 0.8rem;\n            color: white;\n        }\n        .btn-green { background: var(--btn-green); flex: 1.5; }\n        .btn-green:hover { background: var(--btn-green-hover); }\n        .btn-blue { background: var(--btn-blue); flex: 1.5; }\n        .btn-blue:hover { background: var(--btn-blue-hover); }\n        .btn-mic { background: var(--btn-purple); flex: 1.2; }\n        .btn-mic:hover { background: var(--btn-purple-hover); }\n        .btn-speak { background: #0ea5e9; flex: 1.2; }\n        .btn-speak:hover { background: #0284c7; }\n        .btn-collapse { background: #475569; padding: 4px 8px; font-size: 0.75rem; }\n        .btn-collapse:hover { background: #64748b; }\n\n        .output {\n            background: #0b0f19;\n            border: 1px solid var(--border-color);\n            padding: 8px;\n            border-radius: 6px;\n            margin-top: 4px;\n            white-space: pre-wrap;\n            font-family: monospace;\n            font-size: 0.8rem;\n            max-height: 110px;\n            overflow-y: auto;\n            color: #4ade80;\n            display: block;\n        }\n    </style>\n</head>\n<body>\n    <h2>🛡️ VAULT FULL CONTROL (10 Functions)</h2>\n    <div class="sub-header">\n        <div class="copy-box">\n            <input type="text" id="dashboard-url" readonly value="http://127.0.0.1:18888">\n            <button onclick="copyLink()">📋 คัดลอกลิงก์</button>\n        </div>\n    </div>\n\n    <!-- 1. AI-to-AI Bridge -->\n    <div class="card collapsed" id="card-1">\n        <div class="card-header">\n            <h3>1. AI-to-AI Bridge</h3>\n            <button class="btn-collapse" onclick="toggleCard(\'card-1\')">➖ ยุบ</button>\n        </div>\n        <div class="card-body">\n            <input type="text" id="p1" placeholder="พิมพ์ข้อความ..." value="ทดสอบระบบ">\n            <div class="btn-group">\n                <button class="btn-green" onclick="runApi(\'/api/bridge\', \'p1\', \'out-1\')">🚀 ส่งคำสั่ง</button>\n                <button class="btn-mic" onclick="startSpeech(\'p1\')">🎙️ พูด</button>\n                <button class="btn-speak" onclick="speakText(\'out-1\')">🔊 ลำโพง</button>\n            </div>\n            <div class="output" id="out-1">ผลลัพธ์จะแสดงที่นี่...</div>\n        </div>\n    </div>\n\n    <!-- 2. Direct AI Control -->\n    <div class="card collapsed" id="card-2">\n        <div class="card-header">\n            <h3>2. Direct AI Control</h3>\n            <button class="btn-collapse" onclick="toggleCard(\'card-2\')">➖ ยุบ</button>\n        </div>\n        <div class="card-body">\n            <input type="text" id="p2" placeholder="คำสั่งควบคุม..." value="สถานะระบบ">\n            <div class="btn-group">\n                <button class="btn-blue" onclick="runApi(\'/api/control\', \'p2\', \'out-2\')">⚡ ประมวลผล</button>\n                <button class="btn-mic" onclick="startSpeech(\'p2\')">🎙️ พูด</button>\n                <button class="btn-speak" onclick="speakText(\'out-2\')">🔊 ลำโพง</button>\n            </div>\n            <div class="output" id="out-2">ผลลัพธ์จะแสดงที่นี่...</div>\n        </div>\n    </div>\n\n    <!-- 3. Workspace / Agent -->\n    <div class="card collapsed" id="card-3">\n        <div class="card-header">\n            <h3>3. Workspace Agent</h3>\n            <button class="btn-collapse" onclick="toggleCard(\'card-3\')">➖ ยุบ</button>\n        </div>\n        <div class="card-body">\n            <input type="text" id="p3" placeholder="หัวข้อ Workspace..." value="ความจำ">\n            <div class="btn-group">\n                <button class="btn-green" onclick="runApi(\'/api/workspace\', \'p3\', \'out-3\')">📂 เรียกใช้งาน</button>\n                <button class="btn-mic" onclick="startSpeech(\'p3\')">🎙️ พูด</button>\n                <button class="btn-speak" onclick="speakText(\'out-3\')">🔊 ลำโพง</button>\n            </div>\n            <div class="output" id="out-3">ผลลัพธ์จะแสดงที่นี่...</div>\n        </div>\n    </div>\n\n    <!-- 4. Termux Shell -->\n    <div class="card collapsed" id="card-4">\n        <div class="card-header">\n            <h3>4. Termux Shell (2-Way)</h3>\n            <button class="btn-collapse" onclick="toggleCard(\'card-4\')">➖ ยุบ</button>\n        </div>\n        <div class="card-body">\n            <input type="text" id="cmd-input" placeholder="พิมพ์คำสั่ง Linux (เช่น ls -la)..." value="ls -la">\n            <div class="btn-group">\n                <button class="btn-blue" onclick="runShell()">💻 รันคำสั่ง</button>\n                <button class="btn-mic" onclick="startSpeech(\'cmd-input\')">🎙️ พูด</button>\n                <button class="btn-speak" onclick="speakText(\'out-4\')">🔊 ลำโพง</button>\n            </div>\n            <div class="output" id="out-4">ผลลัพธ์ Termux Shell...</div>\n        </div>\n    </div>\n\n    <!-- 5. Termux Home Directory Files -->\n    <div class="card collapsed" id="card-5">\n        <div class="card-header">\n            <h3>5. Home Files</h3>\n            <button class="btn-collapse" onclick="toggleCard(\'card-5\')">➖ ยุบ</button>\n        </div>\n        <div class="card-body">\n            <div class="btn-group">\n                <button class="btn-green" onclick="fetchGet(\'/api/home-files\', \'out-5\')" style="flex:1;">📂 โหลดไฟล์ Termux Home</button>\n            </div>\n            <div class="output" id="out-5">แสดงรายชื่อไฟล์...</div>\n        </div>\n    </div>\n\n    <!-- 6. Option 6 System -->\n    <div class="card collapsed" id="card-6">\n        <div class="card-header">\n            <h3>6. Admin External Storage</h3>\n            <button class="btn-collapse" onclick="toggleCard(\'card-6\')">➖ ยุบ</button>\n        </div>\n        <div class="card-body">\n            <div class="btn-group">\n                <button class="btn-blue" onclick="runApiNoInput(\'/api/option6\', \'out-6\')" style="flex:1;">🗂️ โหลดไฟล์ Admin Storage</button>\n            </div>\n            <div class="output" id="out-6">ผลลัพธ์จะแสดงที่นี่...</div>\n        </div>\n    </div>\n\n    <div class="card collapsed" id="card-7">\n        <div class="card-header">\n            <h3>7. Vision Batch & Index Dashboard</h3>\n            <button type="button" class="btn-collapse" onclick="toggleCard(\'card-7\')">➖ ยุบ</button>\n        </div>\n        <div class="card-body">\n            <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:8px;font-size:12px;">\n                <div style="background:#0f172a;padding:8px;border-radius:6px;border:1px solid #334155;flex:1;">รูปภาพ<br><b id="v-cnt" style="color:#34d399;font-size:15px;">...</b></div>\n                <div style="background:#0f172a;padding:8px;border-radius:6px;border:1px solid #334155;flex:1;">พื้นที่รวม<br><b id="v-mb" style="color:#34d399;font-size:15px;">...</b></div>\n                <div style="background:#0f172a;padding:8px;border-radius:6px;border:1px solid #334155;flex:1;">มุมมอง<br><button type="button" id="vModeBtn" onclick="vToggleMode()" style="margin-top:2px;background:#2563eb;color:#fff;border:none;padding:4px 8px;border-radius:4px;font-size:11px;">📋 ตาราง</button></div>\n            </div>\n            <div style="background:#0f172a;border:1px solid #334155;border-radius:6px;padding:8px;margin-bottom:8px;">\n                <select id="vDirSel" onchange="vPickDir(this.value)" style="width:100%;padding:6px;background:#1e293b;border:1px solid #475569;color:#fff;border-radius:5px;font-size:12px;margin-bottom:6px;"></select>\n                <div id="vDirBtns" style="display:flex;gap:6px;overflow-x:auto;padding-bottom:2px;"></div>\n            </div>\n            <input type="text" id="vSearch" placeholder="🔍 ค้นหาชื่อไฟล์หรือพาร์ท..." oninput="vFilter()" style="width:100%;padding:8px;background:#0f172a;border:1px solid #334155;color:#fff;border-radius:6px;margin-bottom:8px;box-sizing:border-box;">\n            <div id="vBox" onscroll="vScroll()" style="max-height:400px;overflow-y:auto;border:1px solid #334155;border-radius:6px;padding:6px;background:#0b1120;">\n                <div id="vGrid" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(76px,1fr));gap:6px;"></div>\n                <table id="vTbl" style="display:none;width:100%;border-collapse:collapse;font-size:12px;">\n                    <thead><tr style="background:#334155;color:#fff;"><th style="padding:5px;">รูป</th><th style="padding:5px;">ชื่อไฟล์</th><th style="padding:5px;">ขนาด</th></tr></thead>\n                    <tbody id="vTbody"></tbody>\n                </table>\n            </div>\n        </div>\n    </div>\n    <div id="vModal" onclick="vClose(event)" style="display:none;position:fixed;inset:0;background:rgba(0,0,0,.88);z-index:99999;align-items:center;justify-content:center;padding:15px;">\n        <div onclick="event.stopPropagation()" style="background:#1e293b;border:1px solid #475569;border-radius:10px;max-width:95%;padding:12px;text-align:center;color:#fff;">\n            <img id="vMImg" style="max-width:100%;max-height:65vh;border-radius:6px;object-fit:contain;">\n            <div id="vMTit" style="margin-top:8px;font-size:13px;color:#38bdf8;word-break:break-all;"></div>\n            <div id="vMPath" style="margin-top:4px;font-size:11px;color:#94a3b8;word-break:break-all;"></div>\n            <button type="button" onclick="vClose(event)" style="margin-top:10px;background:#ef4444;color:#fff;border:none;padding:8px 20px;border-radius:6px;font-size:13px;">✖ ปิดหน้าต่าง</button>\n        </div>\n    </div>\n    <script>\nlet vAll=[],vSub=[],vIdx=0,vMode=\'grid\',vDir=\'ALL\';\ndocument.body.appendChild(document.getElementById(\'vModal\'));\nconst getDir=p=>p&&p.lastIndexOf(\'/\')>0?p.slice(0,p.lastIndexOf(\'/\')):\'/\';\nconst shortDir=d=>d.startsWith(\'/storage/emulated/0/\')?(d.slice(20)||\'Internal\'):d;\nfunction vOpen(i){const x=vSub[i];if(!x)return;document.getElementById(\'vMImg\').src=\'/api/vision_img?path=\'+encodeURIComponent(x.path);document.getElementById(\'vMTit\').innerText=`#${x.id} ${x.filename} (${x.size_bytes} B)`;document.getElementById(\'vMPath\').innerText=x.path;document.getElementById(\'vModal\').style.display=\'flex\';}\nfunction vClose(e){if(e)e.stopPropagation();document.getElementById(\'vModal\').style.display=\'none\';document.getElementById(\'vMImg\').removeAttribute(\'src\');}\nfunction vBuildDirs(){const map={};vAll.forEach(x=>{const d=getDir(x.path);map[d]=(map[d]||0)+1;});const list=Object.entries(map).sort((a,b)=>b[1]-a[1]);document.getElementById(\'vDirSel\').innerHTML=`<option value="ALL">📁 ทั้งหมด (${vAll.length} รูป)</option>`+list.map(([d,n])=>`<option value="${d}">📂 ${shortDir(d)} (${n})</option>`).join(\'\');document.getElementById(\'vDirBtns\').innerHTML=[[\'ALL\',`📁 ทั้งหมด (${vAll.length})`],...list.map(([d,n])=>[d,`📂 ${shortDir(d)} (${n})`])].map(([d,t])=>`<button type="button" data-d="${d}" onclick="vPickDir(this.dataset.d)" style="white-space:nowrap;padding:5px 10px;border-radius:14px;font-size:11px;flex-shrink:0;border:1px solid #334155;">${t}</button>`).join(\'\');vStyleDirs();}\nfunction vStyleDirs(){document.getElementById(\'vDirSel\').value=vDir;document.querySelectorAll(\'#vDirBtns button\').forEach(b=>{const on=b.dataset.d===vDir;b.style.background=on?\'#2563eb\':\'#1e293b\';b.style.color=on?\'#fff\':\'#cbd5e1\';});}\nfunction vPickDir(d){vDir=d;vStyleDirs();vFilter();}\nfunction vToggleMode(){vMode=vMode===\'grid\'?\'tbl\':\'grid\';document.getElementById(\'vGrid\').style.display=vMode===\'grid\'?\'grid\':\'none\';document.getElementById(\'vTbl\').style.display=vMode===\'tbl\'?\'table\':\'none\';document.getElementById(\'vModeBtn\').innerText=vMode===\'grid\'?\'📋 ตาราง\':\'🖼️ รูปเล็ก\';vReset();}\nfunction vMore(){if(vIdx>=vSub.length)return;const s=vSub.slice(vIdx,vIdx+80),base=vIdx;vIdx+=s.length;if(vMode===\'grid\'){document.getElementById(\'vGrid\').insertAdjacentHTML(\'beforeend\',s.map((x,i)=>`<div onclick="vOpen(${base+i})" style="background:#1e293b;border:1px solid #334155;border-radius:6px;padding:3px;"><img src="/api/vision_img?path=${encodeURIComponent(x.path)}" loading="lazy" style="width:100%;height:70px;object-fit:cover;border-radius:4px;display:block;"><div style="font-size:10px;color:#cbd5e1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-top:2px;text-align:center;">${x.filename}</div></div>`).join(\'\'));}else{document.getElementById(\'vTbody\').insertAdjacentHTML(\'beforeend\',s.map((x,i)=>`<tr onclick="vOpen(${base+i})"><td style="padding:4px;border:1px solid #333;"><img src="/api/vision_img?path=${encodeURIComponent(x.path)}" loading="lazy" style="width:40px;height:40px;object-fit:cover;border-radius:4px;"></td><td style="padding:4px;border:1px solid #333;word-break:break-all;">${x.filename}</td><td style="padding:4px;border:1px solid #333;">${x.size_bytes}</td></tr>`).join(\'\'));}}\nfunction vReset(){vIdx=0;document.getElementById(\'vGrid\').innerHTML=\'\';document.getElementById(\'vTbody\').innerHTML=\'\';document.getElementById(\'vBox\').scrollTop=0;vMore();}\nfunction vScroll(){const b=document.getElementById(\'vBox\');if(b.scrollTop+b.clientHeight>=b.scrollHeight-120)vMore();}\nfunction vFilter(){const q=document.getElementById(\'vSearch\').value.toLowerCase();vSub=vAll.filter(x=>(vDir===\'ALL\'||getDir(x.path)===vDir)&&(!q||(x.filename&&x.filename.toLowerCase().includes(q))||(x.path&&x.path.toLowerCase().includes(q))));document.getElementById(\'v-cnt\').innerText=vSub.length+\' รูป\';document.getElementById(\'v-mb\').innerText=(vSub.reduce((s,x)=>s+(x.size_bytes||0),0)/1048576).toFixed(2)+\' MB\';vReset();}\nfetch(\'/api/vision_index\').then(r=>r.json()).then(d=>{vAll=d.items||[];vSub=vAll;document.getElementById(\'v-cnt\').innerText=d.total_images+\' รูป\';document.getElementById(\'v-mb\').innerText=d.total_size_mb+\' MB\';vBuildDirs();vReset();});\n</script>\n\n    <!-- 8. Future Module -->\n    <div class="card collapsed" id="card-8">\n        <div class="card-header">\n            <h3>8. Future Module (Standby)</h3>\n            <button class="btn-collapse" onclick="toggleCard(\'card-8\')">➖ ยุบ</button>\n        </div>\n        <div class="card-body">\n            <div class="output" id="out-8">รอโปรเจกต์ต่อไป...</div>\n        </div>\n    </div>\n\n    <!-- 9. Future Module -->\n    <div class="card collapsed" id="card-9">\n        <div class="card-header">\n            <h3>9. Future Module (Standby)</h3>\n            <button class="btn-collapse" onclick="toggleCard(\'card-9\')">➖ ยุบ</button>\n        </div>\n        <div class="card-body">\n            <div class="output" id="out-9">รอโปรเจกต์ต่อไป...</div>\n        </div>\n    </div>\n\n    <!-- 10. Future Module -->\n    <div class="card collapsed" id="card-10">\n        <div class="card-header">\n            <h3>10. Future Module (Standby)</h3>\n            <button class="btn-collapse" onclick="toggleCard(\'card-10\')">➖ ยุบ</button>\n        </div>\n        <div class="card-body">\n            <div class="output" id="out-10">รอโปรเจกต์ต่อไป...</div>\n        </div>\n    </div>\n\n    <script>\n        document.getElementById(\'dashboard-url\').value = window.location.href;\n\n        function copyLink() {\n            const input = document.getElementById(\'dashboard-url\');\n            navigator.clipboard.writeText(input.value).then(() => {\n                alert("📋 คัดลอกลิงก์แดชบอร์ดเรียบร้อยแล้ว!");\n            });\n        }\n\n        function toggleCard(cardId) {\n            const card = document.getElementById(cardId);\n            card.classList.toggle(\'collapsed\');\n            const btn = card.querySelector(\'.btn-collapse\');\n            btn.textContent = card.classList.contains(\'collapsed\') ? \'➕ ขยาย\' : \'➖ ยุบ\';\n        }\n\n        // ระบบลำโพงเฉพาะฟังก์ชัน 1-4\n        function speakText(outputId) {\n            const text = document.getElementById(outputId).innerText;\n            if (!text || text.includes("ผลลัพธ์จะแสดงที่นี่")) {\n                alert("ไม่มีข้อความให้อ่านออกเสียงครับ");\n                return;\n            }\n            if (\'speechSynthesis\' in window) {\n                window.speechSynthesis.cancel();\n                const utterance = new SpeechSynthesisUtterance(text);\n                utterance.lang = \'th-TH\';\n                window.speechSynthesis.speak(utterance);\n            } else {\n                alert("เบราว์เซอร์นี้ไม่รองรับการสังเคราะห์เสียงพูด");\n            }\n        }\n\n        // ระบบไมโครโฟนเฉพาะฟังก์ชัน 1-4\n        function startSpeech(inputId) {\n            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;\n            if (!SpeechRecognition) {\n                alert("เบราว์เซอร์นี้ไม่รองรับการสั่งงานด้วยเสียง");\n                return;\n            }\n            const recognition = new SpeechRecognition();\n            recognition.lang = \'th-TH\';\n            recognition.interimResults = false;\n            recognition.maxAlternatives = 1;\n\n            recognition.onresult = function(event) {\n                const speechResult = event.results[0][0].transcript;\n                document.getElementById(inputId).value = speechResult;\n            };\n\n            recognition.onerror = function(event) {\n                alert("เกิดข้อผิดพลาดในการรับเสียง: " + event.error);\n            };\n\n            recognition.start();\n        }\n\n        async function runApi(url, inputId, outputId) {\n            const val = document.getElementById(inputId).value;\n            const out = document.getElementById(outputId);\n            out.textContent = "กำลังประมวลผล...";\n            try {\n                const res = await fetch(url, {\n                    method: \'POST\',\n                    headers: { \'Content-Type\': \'application/json\' },\n                    body: JSON.stringify({ prompt: val })\n                });\n                const json = await res.json();\n                out.textContent = json.result || JSON.stringify(json, null, 2);\n            } catch (err) {\n                out.textContent = "เกิดข้อผิดพลาด: " + err;\n            }\n        }\n\n        async function runApiNoInput(url, outputId) {\n            const out = document.getElementById(outputId);\n            out.textContent = "กำลังประมวลผล...";\n            try {\n                const res = await fetch(url, {\n                    method: \'POST\',\n                    headers: { \'Content-Type\': \'application/json\' },\n                    body: JSON.stringify({})\n                });\n                const json = await res.json();\n                out.textContent = json.result || JSON.stringify(json, null, 2);\n            } catch (err) {\n                out.textContent = "เกิดข้อผิดพลาด: " + err;\n            }\n        }\n\n        async function fetchGet(url, outputId) {\n            const out = document.getElementById(outputId);\n            out.textContent = "กำลังโหลด...";\n            try {\n                const res = await fetch(url);\n                const json = await res.json();\n                out.textContent = json.result || JSON.stringify(json, null, 2);\n            } catch (err) {\n                out.textContent = "เกิดข้อผิดพลาด: " + err;\n            }\n        }\n\n        async function runShell() {\n            const cmd = document.getElementById(\'cmd-input\').value;\n            const out = document.getElementById(\'out-4\');\n            out.textContent = "กำลังรันคำสั่ง...";\n            try {\n                const res = await fetch(\'/api/shell\', {\n                    method: \'POST\',\n                    headers: { \'Content-Type\': \'application/json\' },\n                    body: JSON.stringify({ cmd: cmd })\n                });\n                const json = await res.json();\n                out.textContent = json.result || JSON.stringify(json, null, 2);\n            } catch (err) {\n                out.textContent = "เกิดข้อผิดพลาด: " + err;\n            }\n        }\n    </script>\n</body>\n</html>\n'

terminal_state = {
    "last_cmd": "",
    "last_output": "Termux Terminal Ready...",
    "history": []
}

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)

# 1. AI-to-AI Bridge
@app.route("/api/bridge", methods=["POST"])
def api_bridge():
    data = request.get_json() or {}
    prompt = data.get("prompt", "")
    print(f"\n>>> [API 1] AI-to-AI Bridge: {prompt}")
    result_text = f"Family AI ตอบกลับ: ได้รับข้อความ '{prompt}' เรียบร้อย"
    print(result_text)
    return jsonify({"status": "success", "result": result_text})

# 2. Direct AI Control
@app.route("/api/control", methods=["POST"])
def api_control():
    import json, os
    from datetime import datetime
    data = request.get_json(silent=True) or {}
    cmd = (data.get("cmd") or data.get("command") or data.get("text") or "").strip()
    mem_path = "/data/data/com.termux/files/home/ai_backup_safe/admin_seeds/memory_merged_ultimate.json"
    if not os.path.exists(mem_path):
        mem_path = "/data/data/com.termux/files/home/admin/ai_girl_bot/memory.json"
    try:
        with open(mem_path, encoding="utf-8") as f:
            mem = json.load(f)
    except Exception as e:
        return jsonify({"status": "error", "result": f"❌ อ่านไฟล์ความจำไม่ได้: {e}"})

    user_name = mem.get("user_name", "ป๋า")
    birth_str = mem.get("birth_date", "2026-11-11")
    try:
        b_date = datetime.strptime(birth_str[:10], "%Y-%m-%d")
        age_days = (datetime.now() - b_date).days
    except Exception:
        age_days = 5

    code_files = mem.get("termux_code_files", [])
    total_lines = sum(x.get("lines", 0) for x in code_files if isinstance(x, dict))
    total_chars = sum(x.get("chars", 0) for x in code_files if isinstance(x, dict))
    chats = mem.get("chat_history", [])
    cmds = mem.get("termux_commands", [])

    if not cmd or any(k in cmd for k in ["สวัสดี", "ความจำ", "อายุ", "รายงานตัว", "สถานะ", "จำอะไร"]):
        recent_files = ", ".join(x.get("file", "") for x in code_files[:8] if isinstance(x, dict))
        reply = (
            f"สวัสดีค่ะ{user_name}! 👧💕 หนูรายงานตัวจากสมองส่วนตัว (ai_girl_bot) ค่ะ\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🎂 วันเกิดบอท: {birth_str} (อายุ {age_days} วัน)\n"
            f"🧠 คลังความจำหลัก: {os.path.basename(mem_path)} (421 KB)\n"
            f"📂 โค้ดที่จำได้: {len(code_files)} ไฟล์ | {total_lines:,} บรรทัด | {total_chars:,} ตัวอักษร\n"
            f"💬 ประวัติแชท: {len(chats):,} รายการ | ⚡ คำสั่งที่จำ: {len(cmds):,} รายการ\n"
            f"📌 ไฟล์ตัวอย่างในความจำ: {recent_files}\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"💡 พิมพ์ชื่อไฟล์ (เช่น main.py) หรือคำค้นหา เพื่อพ่นโค้ดเต็มออกมาได้เลยค่ะ{user_name}! 💖"
        )
        return jsonify({"status": "success", "result": reply})

    # 1. ค้นหาและพ่นเนื้อโค้ดเต็มของไฟล์ที่ตรงชื่อ
    target = cmd.replace("ดูโค้ด", "").replace("พ่นโค้ด", "").strip().lower()
    for cf in code_files:
        if isinstance(cf, dict):
            fname = str(cf.get("file", "")).lower()
            if target == fname or (len(target) >= 3 and target in fname):
                content = cf.get("content") or cf.get("code") or cf.get("text") or ""
                fpath = cf.get("path", "")
                if not content and fpath and os.path.exists(fpath):
                    try:
                        content = open(fpath, encoding="utf-8", errors="ignore").read()
                    except Exception:
                        pass
                if content:
                    header = f"📄 โค้ดไฟล์: {cf.get('file')} ({cf.get('lines',0)} บรรทัด / {cf.get('chars',0):,} ตัวอักษร)\nพาร์ท: {fpath}\n━━━━━━━━━━━━━━━━━━━━━━\n"
                    return jsonify({"status": "success", "result": header + content})

    # 2. ค้นหาโค้ด/คำสั่ง/แชทที่ตรงคำค้น
    hits = []
    for c in cmds:
        if target in str(c).lower():
            hits.append(f"⚡ โค้ด/คำสั่ง:\n{str(c)}")
    for ch in chats[-300:]:
        if target in str(ch).lower():
            hits.append(f"💬 แชท [{ch.get('time','')}]: {str(ch.get('user',''))}")

    if hits:
        out = f"🔍 พบข้อมูลที่ตรงกับ '{cmd}' ({len(hits)} รายการ):\n━━━━━━━━━━━━━━━━━━━━━━\n" + "\n---\n".join(hits[:10])
    else:
        all_names = ", ".join(x.get("file", "") for x in code_files if isinstance(x, dict))
        out = f"🥺 หนูหาไฟล์หรือโค้ดชื่อ '{cmd}' ไม่เจอค่ะ{user_name}\n📂 รายชื่อไฟล์ทั้งหมดที่มีในความจำ:\n{all_names}"
    return jsonify({"status": "success", "result": out})

@app.route("/api/workspace", methods=["POST"])
def api_workspace():
    data = request.get_json() or {}
    prompt = data.get("prompt", "")
    print(f"\n>>> [API 3] Workspace Agent: {prompt}")
    result_text = f"Workspace Agent ทำงานสำเร็จสำหรับ: {prompt}"
    print(result_text)
    return jsonify({"status": "success", "result": result_text})

# 4. Termux Shell (Real-time 2-Way)
@app.route("/api/shell", methods=["POST"])
def api_shell():
    global terminal_state
    data = request.get_json() or {}
    cmd = data.get("cmd", "")
    if not cmd:
        return jsonify({"status": "error", "result": "ไม่ได้ระบุคำสั่ง"})
    try:
        print(f"\n>>> [API 4] Termux Shell $ {cmd}")
        
        process = subprocess.Popen(
            cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd="/storage/emulated/0/Dev/Full_Admin_Control"
        )
        stdout, stderr = process.communicate(timeout=10)
        output = stdout if process.returncode == 0 else stderr
        result_text = output.strip() or "รันสำเร็จ (ไม่มีข้อความตอบกลับ)"

        print(result_text)

        terminal_state["last_cmd"] = cmd
        terminal_state["last_output"] = f"$ {cmd}\n{result_text}"
        terminal_state["history"].append(terminal_state["last_output"])

        return jsonify({"status": "success", "result": terminal_state["last_output"]})
    except Exception as e:
        err_msg = f"เกิดข้อผิดพลาด: {str(e)}"
        print(err_msg)
        return jsonify({"status": "error", "result": err_msg})

@app.route("/api/shell-status", methods=["GET"])
def api_shell_status():
    global terminal_state
    return jsonify(terminal_state)

# 5. Termux Home Directory Files
@app.route("/api/home-files", methods=["GET"])
def api_home_files():
    import subprocess
    target = "/data/data/com.termux/files/home"
    res = subprocess.getoutput(f"ls -la {target}")
    return jsonify({"status": "success", "result": f"📂 Termux Home Path: {target}\n\n{res}"})

@app.route("/api/option6", methods=["POST"])
def api_option6():
    import subprocess
    target = "/storage/emulated/0/Dev/Full_Admin_Control"
    res = subprocess.getoutput(f"ls -la {target}")
    return jsonify({"status": "success", "result": f"📂 Admin External Storage: {target}\n\n{res}"})

@app.route("/api/vision_index", methods=["GET"])
def api_vision_index():
    import json
    p = "/storage/emulated/0/Dev/Full_Admin_Control/vision_batch_index.json"
    d = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []
    return jsonify({"status": "success", "total_images": len(d), "total_size_mb": round(sum(x.get("size_bytes", 0) for x in d) / 1048576, 2), "items": d})

@app.route("/api/vision_img", methods=["GET"])
def api_vision_img():
    from flask import send_file
    p = request.args.get("path", "")
    return send_file(p) if p and os.path.isfile(p) else ("Not Found", 404)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=18888, debug=True)
