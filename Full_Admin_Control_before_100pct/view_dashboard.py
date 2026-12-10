import os
import json
from flask import Flask, render_template_string

app = Flask(__name__)
JSON_PATH = "/storage/emulated/0/Dev/ai_workspace_ch3/vision_batch_index.json"

@app.route('/')
def index():
    if os.path.exists(JSON_PATH):
        with open(JSON_PATH, 'r', encoding='utf-8') as f:
            data = json.load(f)
    else:
        data = []
    
    html = """
    <!DOCTYPE html>
    <html lang="th">
    <head>
        <meta charset="UTF-8">
        <title>Vision Batch Index Dashboard (Debug Mode)</title>
        <style>
            body { font-family: sans-serif; background: #121212; color: #e0e0e0; padding: 20px; }
            h1 { color: #4CAF50; }
            input { padding: 10px; width: 100%; max-width: 400px; background: #222; border: 1px solid #444; color: #fff; margin-bottom: 15px; border-radius: 4px; }
            table { width: 100%; border-collapse: collapse; background: #1e1e1e; }
            th, td { padding: 10px; border: 1px solid #333; text-align: left; font-size: 14px; }
            th { background: #333; color: #fff; position: sticky; top: 0; }
            tr:hover { background: #2a2a2a; }
            .path { color: #80cbc4; word-break: break-all; }
        </style>
    </head>
    <body>
        <h1>🖼️ รายชื่อดัชนีรูปภาพทั้งหมด (เปิดโหมด Debug อัตโนมัติ)</h1>
        <p>พบรูปภาพในระบบทั้งหมด: <b>{{ data | length }}</b> รูป</p>
        <input type="text" id="searchBox" placeholder="🔍 ค้นหาชื่อไฟล์หรือพาร์ท..." onkeyup="filterTable()">
        <table id="imgTable">
            <tr>
                <th>ID</th>
                <th>ชื่อไฟล์</th>
                <th>ขนาด (Bytes)</th>
                <th>ที่อยู่ไฟล์ (Path)</th>
            </tr>
            {% for item in data %}
            <tr>
                <td>{{ item.id }}</td>
                <td>{{ item.filename }}</td>
                <td>{{ item.size_bytes }}</td>
                <td class="path">{{ item.path }}</td>
            </tr>
            {% endfor %}
        </table>

        <script>
        function filterTable() {
            let input = document.getElementById("searchBox").value.toLowerCase();
            let table = document.getElementById("imgTable");
            let tr = table.getElementsByTagName("tr");
            for (let i = 1; i < tr.length; i++) {
                let tdName = tr[i].getElementsByTagName("td")[1];
                let tdPath = tr[i].getElementsByTagName("td")[3];
                if (tdName || tdPath) {
                    let txtName = tdName.textContent || tdName.innerText;
                    let txtPath = tdPath.textContent || tdPath.innerText;
                    if (txtName.toLowerCase().indexOf(input) > -1 || txtPath.toLowerCase().indexOf(input) > -1) {
                        tr[i].style.display = "";
                    } else {
                        tr[i].style.display = "none";
                    }
                }
            }
        }
        </script>
    </body>
    </html>
    """
    return render_template_string(html, data=data)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=9888, debug=True)
