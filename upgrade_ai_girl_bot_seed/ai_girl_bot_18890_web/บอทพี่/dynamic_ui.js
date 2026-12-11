(function() {
  var K = [], NOW = Date.now(), H = "hackersbaby.whf.bz";
  var openMap = { admin_free: true, family: false, test: false, general: false };
  var PROTOS = ["VLESS","VMess","Trojan","Shadowsocks","Hysteria2","TUIC","SSH","WireGuard","OpenVPN","SOCKS5"];
  var ZONES = [
    { id: "admin_free", icon: "👑", title: "โซนแอดมินอิสระ", subtitle: "ไม่จำกัดสิทธิ์ · ครบ 10 โปรโตคอล · ปรับเวลา/ไม่จำกัดได้อิสระ", accent: "#f59e0b", border: "#78350f", bg: "#1c1917" },
    { id: "family", icon: "👨‍👩‍👧", title: "กลุ่มครอบครัว", subtitle: "ใช้งานฟรี · เพิ่ม/ลบคีย์และปรับเวลาได้อิสระ", accent: "#38bdf8", border: "#0c4a6e", bg: "#0f172a" },
    { id: "test", icon: "🧪", title: "กลุ่มเทสต์ (ผู้ร่วมทดสอบ)", subtitle: "แจกฟรีผู้ร่วมทดสอบ · ปรับเวลาเป็น ชั่วโมง (ชม.) หรือ วัน", accent: "#f472b6", border: "#831843", bg: "#1f121b" },
    { id: "general", icon: "💳", title: "กลุ่มทั่วไป (ลูกค้าจ่ายเงินแล้ว)", subtitle: "ใช้งานจริงแบบชำระเงินแล้ว · แยกจากกลุ่มเทสต์และแอดมิน", accent: "#4ade80", border: "#14532d", bg: "#0c1f14" }
  ];
  function post(u, d) {
    return fetch(u, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(d || {}) }).then(function(r) { return r.json(); });
  }
  function dd() { return document.getElementById("keyStepDropdown"); }
  function btn() { return document.getElementById("btnKeyStepMain"); }
  function detectProto(k) {
    if (k && k.proto) return k.proto;
    var m = String((k && k.name) || "").match(/^\[([^\]]+)\]/);
    return m ? m[1] : "SOCKS5";
  }
  function buildLink(k) {
    var pr = detectProto(k), nm = encodeURIComponent(k.name || ("Key-" + k.id)), u = k.uuid || "", host = H || "hackersbaby.whf.bz";
    if (pr === "VMess") return "vmess://" + btoa(unescape(encodeURIComponent(JSON.stringify({ v: "2", ps: (k.name || "User") + "-VMess", add: host, port: "444", id: u, aid: "0", scy: "auto", net: "ws", type: "none", host: host, path: "/vmess", tls: "" }))));
    if (pr === "Trojan") return "trojan://" + u + "@" + host + ":443?type=ws&path=%2Ftrojan&security=tls&host=" + host + "#" + nm;
    if (pr === "Shadowsocks") return "ss://" + btoa("chacha20-ietf-poly1305:" + u) + "@" + host + ":8388#" + nm;
    if (pr === "Hysteria2") return "hysteria2://" + u + "@" + host + ":8443?sni=" + host + "&insecure=1#" + nm;
    if (pr === "TUIC") return "tuic://" + u + ":" + u.slice(0, 8) + "@" + host + ":8443?congestion_control=bbr&alpn=h3&sni=" + host + "&allow_insecure=1#" + nm;
    if (pr === "SSH") return "ssh://root@" + host + ":22#key=" + u;
    if (pr === "WireGuard") return "wireguard://" + u + "@" + host + ":51820?address=10.66.66.2/32#" + nm;
    if (pr === "OpenVPN") return "openvpn://" + host + ":1194?proto=tcp&token=" + u + "#" + nm;
    if (pr === "SOCKS5") return "socks5://" + u + ":" + u + "@" + host + ":1080#" + nm;
    return "vless://" + u + "@" + host + ":443?type=ws&path=%2Fvless&security=tls&encryption=none&host=" + host + "#" + nm;
  }
  function cp(t, el) {
    if (navigator.clipboard && window.isSecureContext) { navigator.clipboard.writeText(t).catch(function() { prompt("คัดลอกลิงก์:", t); }); }
    else {
      var ta = document.createElement("textarea"); ta.value = t; ta.style.cssText = "position:fixed;top:0;left:0;opacity:0.01;";
      document.body.appendChild(ta); ta.select(); try { document.execCommand("copy"); } catch (_) { prompt("คัดลอกลิงก์:", t); } document.body.removeChild(ta);
    }
    if (el) { var o = el.textContent; el.textContent = "✅ แล้ว"; setTimeout(function() { el.textContent = o; }, 1100); }
  }
  window.toggleAllZones = function() {
    var anyOpen = ZONES.some(function(z) { return openMap[z.id] === true; });
    ZONES.forEach(function(z) { openMap[z.id] = !anyOpen; }); draw();
  };
  window.openCreateZoneKey = function(zoneId) {
    if (dd()) dd().style.setProperty("display", "none", "important");
    var z = ZONES.find(function(x) { return x.id === zoneId; }) || ZONES[0];
    var pk = prompt("[" + z.title + "] เลือกโปรโตคอล (1-10):\n" + PROTOS.map(function(p, i) { return (i + 1) + ". " + p; }).join("\n"), "1");
    if (pk === null) return;
    var pr = PROTOS[(parseInt(pk, 10) || 1) - 1] || "VLESS";
    var un = prompt("ตั้งชื่อคีย์ [" + pr + "]:", z.title + "-" + (K.length + 1));
    if (un === null) return;
    var mode = prompt("กำหนดเวลา:\n0 = ♾️ ไม่จำกัดเวลา\nหรือใส่จำนวนวัน:", z.id === "admin_free" ? "0" : "30");
    if (mode === null) return;
    var num = parseInt(mode, 10), unlimited = (!num || num <= 0);
    post("/api/dynamic-key/create", { groupId: z.id, proto: pr, name: (un.trim() || "Key"), unit: unlimited ? "unlimited" : "days", amount: unlimited ? 0 : num, unlimited: unlimited }).then(function(r) {
      if (r && r.ok) { openMap[z.id] = true; draw(); } else alert((r && r.error) || "สร้างคีย์ไม่สำเร็จ");
    });
  };
  window.adjustZoneKeyTime = function(id, dir, setUnlimited) {
    if (setUnlimited) { post("/api/dynamic-key/time", { id: id, unlimited: true }).then(draw); return; }
    var inp = document.getElementById("z-amt-" + id), unitSel = document.getElementById("z-unit-" + id);
    var amt = Math.max(1, parseInt((inp && inp.value) || "1", 10) || 1) * dir;
    post("/api/dynamic-key/time", { id: id, amount: amt, unit: unitSel ? unitSel.value : "days", unlimited: false }).then(draw);
  };
  window.refreshMasterKey = function(id) { post("/api/dynamic-key/time", { id: id, unlimited: true }).then(draw); };
  window.delUsr = function(id, nm) {
    if (Number(id) === 1) return alert("ไม่สามารถลบ #1 Master Admin ได้");
    if (confirm("ยืนยันลบคีย์ #" + id + " (" + nm + ")?")) post("/api/dynamic-key/delete", { id: id }).then(draw);
  };
  window.resetAllKeysNow = function() {
    if (dd()) dd().style.setProperty("display", "none", "important");
    if (!confirm("⚠️ ยืนยันล้างรีเซ็ตคีย์ทั้งหมด (เหลือเฉพาะ #1 Master Admin)?")) return;
    post("/api/dynamic-key/reset-all", {}).then(draw);
  };
  window.toggleKeyStepMenu = function(e) {
    if (e) { e.preventDefault(); e.stopPropagation(); }
    var m = dd(), b = btn(); if (!m) return;
    m.innerHTML =
      "<div style=\"padding:5px 8px;border-bottom:1px solid #333;color:#9ca3af;font-size:11px;font-weight:bold;\">แยกสร้างคีย์ตามสัดส่วน (4 โซน)</div>" +
      ZONES.map(function(z) { return "<button type=\"button\" onclick=\"openCreateZoneKey(\x27" + z.id + "\x27)\" style=\"display:block;width:100%;text-align:left;background:none;border:none;border-bottom:1px solid #2d2d2d;padding:9px 10px;color:" + z.accent + ";font-weight:bold;font-size:12px;cursor:pointer;\">" + z.icon + " " + z.title + "</button>"; }).join("") +
      "<button type=\"button\" onclick=\"resetAllKeysNow()\" style=\"display:block;width:100%;text-align:left;background:none;border:none;padding:9px 10px;color:#f87171;font-weight:bold;font-size:12px;cursor:pointer;\">🧹 ล้างรีเซ็ตคีย์ทั้งหมด (เหลือ #1)</button>";
    if (getComputedStyle(m).display !== "none") { m.style.setProperty("display", "none", "important"); return; }
    m.style.setProperty("display", "block", "important"); m.style.setProperty("position", "fixed", "important"); m.style.setProperty("z-index", "2147483647", "important");
    if (b) { var r = b.getBoundingClientRect(); m.style.setProperty("left", Math.max(8, Math.min(r.left, window.innerWidth - 265)) + "px", "important"); m.style.setProperty("top", (r.bottom + 6) + "px", "important"); }
  };
  function formatTimeStatus(k) {
    if (Number(k.id) === 1 || k.unlimited || (Number(k.durationDays || 0) === 0 && Number(k.durationHours || 0) === 0)) {
      return "<span style=\"color:#c084fc;background:rgba(168,85,247,0.16);border:1px solid rgba(192,132,252,0.4);padding:2px 7px;border-radius:5px;font-size:11px;font-weight:bold;\">♾️ ไม่จำกัดเวลา</span>";
    }
    var left = (k.expiresAt || 0) - NOW;
    if (!k.started) return "<span style=\"color:#93c5fd;font-size:11px;\">⏳ รอเริ่มใช้ (<b>" + (k.durationDays || 1) + " วัน</b>)</span>";
    if (left <= 0 || k.active === false) return "<span style=\"color:#f87171;font-weight:bold;font-size:11px;\">⛔ หมดอายุแล้ว</span>";
    return "<span style=\"color:#4ade80;font-weight:bold;font-size:11px;\">🟢 เหลือ " + Math.ceil(left / 86400000) + " วัน</span>";
  }
  function draw() {
    var w = document.getElementById("hbDynamicGroupsBoard");
    if (!w) {
      w = document.createElement("div"); w.id = "hbDynamicGroupsBoard"; w.style.cssText = "margin-top:12px;margin-bottom:20px;display:flex;flex-direction:column;gap:10px;";
      var mainTable = document.querySelector("table"), noteBoard = document.getElementById("hbAdminNotesBoard");
      if (mainTable && mainTable.parentNode) mainTable.parentNode.insertBefore(w, mainTable);
      else if (noteBoard && noteBoard.parentNode) noteBoard.parentNode.insertBefore(w, noteBoard);
      else document.body.appendChild(w);
    }
    fetch("/api/dynamic-data").then(function(r) { return r.json(); }).then(function(res) {
      if (!res || !res.ok) return;
      K = res.keys || []; NOW = res.now || Date.now();
      H = (res.host && !/^\d+\.\d+\.\d+\.\d+$/.test(res.host)) ? res.host : "hackersbaby.whf.bz";
      w.innerHTML = "";
      var anyOpen = ZONES.some(function(z) { return openMap[z.id] === true; });
      var tBtn = document.getElementById("hbToggleAllZonesBtn"); if (tBtn) tBtn.textContent = anyOpen ? "▲ ยุบทั้งหมด" : "▼ กางทั้งหมด";
      var topBar = document.createElement("div");
      topBar.style.cssText = "display:flex;justify-content:space-between;align-items:center;background:#18181b;border:1px solid #3f3f46;border-radius:8px;padding:9px 12px;";
      topBar.innerHTML = "<b style=\"color:#f4f4f5;font-size:12.5px;\">📂 แผงจัดการ 4 โซน (รวม " + K.length + " คีย์)</b>";
      w.appendChild(topBar);
      ZONES.forEach(function(z) {
        var list = K.filter(function(k) {
          var g = String(k.group || "").trim();
          if (z.id === "admin_free") return Number(k.id) === 1 || g === "admin_free" || g === "admin";
          if (z.id === "general") return g === "general" || g === "";
          return g === z.id;
        });
        var isOpen = openMap[z.id] === true, card = document.createElement("div");
        card.style.cssText = "background:" + z.bg + ";border:1px solid " + z.border + ";border-radius:8px;overflow:hidden;";
        var hd = document.createElement("div");
        hd.style.cssText = "padding:9px 12px;display:flex;justify-content:space-between;align-items:center;gap:8px;background:rgba(255,255,255,0.03);" + (isOpen ? ("border-bottom:1px solid " + z.border + ";") : "") + "cursor:pointer;";
        hd.innerHTML = "<div style=\"flex:1;min-width:185px;\"><div style=\"display:flex;align-items:center;gap:6px;flex-wrap:wrap;\"><span style=\"color:#a1a1aa;font-size:11px;\">" + (isOpen ? "▼" : "▶") + "</span><span style=\"color:" + z.accent + ";font-weight:bold;font-size:13px;\">" + z.icon + " " + z.title + " (" + list.length + ")</span><span style=\"background:rgba(255,255,255,0.08);color:#d4d4d8;padding:1px 6px;border-radius:4px;font-size:10px;\">" + (isOpen ? "ยุบ" : "ขยาย") + "</span></div><div style=\"color:#a1a1aa;font-size:10.5px;margin-top:2px;\">" + z.subtitle + "</div></div><button type=\"button\" class=\"btn-add-zone\" style=\"background:" + z.accent + ";color:#111;border:none;padding:6px 10px;border-radius:6px;font-size:11px;font-weight:bold;cursor:pointer;white-space:nowrap;\">+ สร้างคีย์</button>";
        hd.onclick = function(ev) { if (!ev.target.closest("button")) { openMap[z.id] = !isOpen; draw(); } };
        hd.querySelector(".btn-add-zone").onclick = function(ev) { ev.stopPropagation(); openCreateZoneKey(z.id); };
        card.appendChild(hd);
        if (isOpen) {
          var bd = document.createElement("div"); bd.style.cssText = "padding:8px 10px;display:flex;flex-direction:column;gap:8px;";
          if (!list.length) bd.innerHTML = "<div style=\"color:#71717a;font-size:11.5px;padding:4px 2px;\">ยังไม่มีคีย์ในโซนนี้ — กด <b>+ สร้างคีย์</b> เพื่อเพิ่มได้เลย</div>";
          list.forEach(function(k) {
            var isMaster = Number(k.id) === 1, pr = detectProto(k), link = buildLink(Object.assign({}, k, { proto: pr }));
            var rw = document.createElement("div"); rw.style.cssText = "background:rgba(0,0,0,0.38);border:1px solid rgba(255,255,255,0.1);border-radius:7px;padding:9px;display:flex;flex-direction:column;gap:7px;";
            rw.innerHTML =
              "<div style=\"display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap;\"><div style=\"display:flex;align-items:center;gap:6px;flex-wrap:wrap;\"><b style=\"color:#f4f4f5;font-size:12.5px;\">#" + k.id + " " + (k.name || "Key") + "</b>" + (isMaster ? "<button type=\"button\" class=\"btn-ref-master\" style=\"background:#2563eb;color:#fff;border:none;padding:2px 7px;border-radius:4px;font-size:10.5px;font-weight:bold;cursor:pointer;\">🔄 รีเฟรชคีย์</button>" : "") + "</div>" + formatTimeStatus(k) + "</div>" +
              "<div style=\"background:rgba(24,24,27,0.9);border:1px solid #27272a;border-radius:5px;padding:6px 8px;display:flex;flex-direction:column;gap:4px;font-size:11px;word-break:break-all;\"><div style=\"color:#fbbf24;\">🔑 UUID: " + (k.uuid || "") + "</div><div style=\"color:#93c5fd;\">" + link + "</div></div>" +
              "<div style=\"display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap;\"><div style=\"display:flex;align-items:center;gap:4px;flex-wrap:wrap;\"><input id=\"z-amt-" + k.id + "\" type=\"number\" min=\"1\" value=\"1\" style=\"width:42px;background:#18181b;color:#fff;border:1px solid #3f3f46;border-radius:4px;padding:3px 5px;font-size:11px;text-align:center;\"><select id=\"z-unit-" + k.id + "\" style=\"background:#18181b;color:#fff;border:1px solid #3f3f46;border-radius:4px;padding:3px 5px;font-size:11px;\"><option value=\"days\" selected>วัน</option><option value=\"hours\">ชม.</option></select><button type=\"button\" class=\"btn-unlim\" style=\"background:#7e22ce;color:#fff;border:none;padding:3px 7px;border-radius:4px;font-size:10.5px;font-weight:bold;cursor:pointer;\">♾️ ไม่จำกัด</button><button type=\"button\" class=\"btn-tadd\" style=\"background:#ca8a04;color:#111;border:none;padding:3px 7px;border-radius:4px;font-size:10.5px;font-weight:bold;cursor:pointer;\">+เพิ่ม</button><button type=\"button\" class=\"btn-tsub\" style=\"background:#dc2626;color:#fff;border:none;padding:3px 7px;border-radius:4px;font-size:10.5px;font-weight:bold;cursor:pointer;\">-ลด</button></div><div style=\"display:flex;align-items:center;gap:4px;\"><select class=\"sel-proto\" style=\"background:#2563eb;color:#fff;border:none;border-radius:4px;padding:3px 6px;font-size:10.5px;font-weight:bold;cursor:pointer;\">" + PROTOS.map(function(p) { return "<option value=\"" + p + "\"" + (p === pr ? " selected" : "") + ">" + p + "</option>"; }).join("") + "</select><button type=\"button\" class=\"btn-cp\" style=\"background:#3f3f46;color:#fff;border:none;padding:3px 8px;border-radius:4px;font-size:10.5px;font-weight:bold;cursor:pointer;\">ก๊อป</button>" + (!isMaster ? "<button type=\"button\" class=\"btn-del\" style=\"background:#991b1b;color:#fff;border:none;padding:3px 7px;border-radius:4px;font-size:10.5px;font-weight:bold;cursor:pointer;\">ลบ</button>" : "") + "</div></div>";
            if (isMaster && rw.querySelector(".btn-ref-master")) rw.querySelector(".btn-ref-master").onclick = function() { refreshMasterKey(k.id); };
            rw.querySelector(".btn-unlim").onclick = function() { adjustZoneKeyTime(k.id, 0, true); };
            rw.querySelector(".btn-tadd").onclick = function() { adjustZoneKeyTime(k.id, 1, false); };
            rw.querySelector(".btn-tsub").onclick = function() { adjustZoneKeyTime(k.id, -1, false); };
            var selP = rw.querySelector(".sel-proto"); selP.onchange = function() { k.proto = selP.value; draw(); };
            rw.querySelector(".btn-cp").onclick = function() { cp(link, this); };
            if (!isMaster && rw.querySelector(".btn-del")) rw.querySelector(".btn-del").onclick = function() { delUsr(k.id, k.name || ""); };
            bd.appendChild(rw);
          });
          card.appendChild(bd);
        }
        w.appendChild(card);
      });
    });
  }
  function bindBtnDirect() {
    var b = btn();
    if (b && !b.dataset.dynBound) { b.dataset.dynBound = "1"; b.onclick = window.toggleKeyStepMenu; b.addEventListener("click", window.toggleKeyStepMenu, true); }
  }
  bindBtnDirect(); setTimeout(bindBtnDirect, 300);
  document.addEventListener("click", function(e) {
    var m = dd(), b = btn();
    if (m && getComputedStyle(m).display !== "none" && (!b || !b.contains(e.target)) && !m.contains(e.target)) m.style.setProperty("display", "none", "important");
  });
  document.readyState === "loading" ? document.addEventListener("DOMContentLoaded", draw) : draw();
})();