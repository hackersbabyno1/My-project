import os
ROOT = "/storage/emulated/0/Dev/master_vpn_app"
code = r"""package com.mastervpn.app
import android.app.Activity
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.net.VpnService
import android.os.Bundle
import android.widget.*
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AppCompatActivity
import kotlinx.coroutines.*
import org.json.JSONArray
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL

class MainActivity : AppCompatActivity() {
    private val vpsApiUrl = "http://162.35.47.89:3000/api/app/profiles"
    private val profiles = mutableListOf<ProfileItem>()
    private lateinit var adapter: ArrayAdapter<String>
    private var selectedProfile: ProfileItem? = null
    private lateinit var tvSelected: TextView
    private lateinit var tvStatus: TextView
    private lateinit var btnConnect: Button

    private val vpnPermLauncher = registerForActivityResult(ActivityResultContracts.StartActivityForResult()) { res ->
        if (res.resultCode == Activity.RESULT_OK) startSelectedVpn() else Toast.makeText(this, "กรุณาอนุญาตสิทธิ์ VPN ก่อน", Toast.LENGTH_SHORT).show()
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        tvSelected = findViewById(R.id.tvSelectedProfile); tvStatus = findViewById(R.id.tvStatusLog); btnConnect = findViewById(R.id.btnConnect)
        val listView = findViewById<ListView>(R.id.listProfiles)
        adapter = ArrayAdapter(this, android.R.layout.simple_list_item_1, mutableListOf())
        listView.adapter = adapter
        loadSavedProfiles()
        if (profiles.isEmpty()) syncFromVps()

        listView.setOnItemClickListener { _, _, pos, _ ->
            val item = profiles[pos]
            if (item.protocol.equals("OpenVPN", true)) { startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(item.uri))); return@setOnItemClickListener }
            selectedProfile = item
            tvSelected.text = "โปรไฟล์ที่เลือก: ${item.name} (${item.protocol})"
        }
        btnConnect.setOnClickListener {
            if (MasterVpnService.isRunning) { startService(Intent(this, MasterVpnService::class.java).apply { action = MasterVpnService.ACTION_STOP }); updateBtn(false); tvStatus.text = "สถานะ: ตัดการเชื่อมต่อแล้ว" }
            else { val prep = VpnService.prepare(this); if (prep != null) vpnPermLauncher.launch(prep) else startSelectedVpn() }
        }
        findViewById<Button>(R.id.btnSyncVps).setOnClickListener { syncFromVps() }
        findViewById<Button>(R.id.btnPasteUri).setOnClickListener { importFromClipboard() }
    }

    override fun onResume() { super.onResume(); updateBtn(MasterVpnService.isRunning) }
    private fun updateBtn(on: Boolean) { btnConnect.text = if (on) "ตัดการเชื่อมต่อ (DISCONNECT)" else "เชื่อมต่อ VPN (CONNECT)"; btnConnect.setBackgroundColor(if (on) 0xFFEF4444.toInt() else 0xFF10B981.toInt()) }

    private fun startSelectedVpn() {
        val t = selectedProfile ?: profiles.firstOrNull { !it.protocol.equals("OpenVPN", true) } ?: return
        startForegroundService(Intent(this, MasterVpnService::class.java).apply { action = MasterVpnService.ACTION_START; putExtra(MasterVpnService.EXTRA_URI, t.uri); putExtra(MasterVpnService.EXTRA_NAME, t.name) })
        updateBtn(true); tvStatus.text = "สถานะ: เชื่อมต่อผ่าน ${t.name} แล้ว"
    }

    private fun syncFromVps() {
        tvStatus.text = "สถานะ: กำลังซิงก์จาก 162.35.47.89:3000..."
        CoroutineScope(Dispatchers.IO).launch {
            try {
                val conn = (URL(vpsApiUrl).openConnection() as HttpURLConnection).apply { connectTimeout = 6000; readTimeout = 6000 }
                val arr = JSONObject(conn.inputStream.bufferedReader().readText()).getJSONArray("profiles")
                val keepExt = profiles.filter { it.isExternal }
                val fresh = mutableListOf<ProfileItem>()
                for (i in 0 until arr.length()) { val p = arr.getJSONObject(i); val rank = p.getInt("rank"); val proto = p.getString("protocol"); val role = p.getString("role"); fresh.add(ProfileItem(rank, "#$rank $proto - $role", proto, role, p.getString("uri"), false)) }
                fresh.addAll(keepExt)
                withContext(Dispatchers.Main) { profiles.clear(); profiles.addAll(fresh); saveProfiles(); refreshUi(); tvStatus.text = "สถานะ: ซิงก์สำเร็จ (${arr.length()} โปรโตคอล)" }
            } catch (e: Exception) { withContext(Dispatchers.Main) { tvStatus.text = "สถานะ: ซิงก์ไม่สำเร็จ (${e.message})" } }
        }
    }

    private fun importFromClipboard() {
        val cm = getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
        val lines = (cm.primaryClip?.getItemAt(0)?.text?.toString()?.trim() ?: "").lines().map { it.trim() }.filter { it.contains("://") }
        var added = 0
        for (line in lines) {
            try { UriToSingBoxParser.buildFullSingBoxConfig(line); profiles.add(ProfileItem(99, "[ภายนอก] ${UriToSingBoxParser.extractDisplayName(line, profiles.size + 1)}", line.substringBefore("://").uppercase(), "นำเข้าเอง", line, true)); added++ } catch (_: Exception) {}
        }
        if (added > 0) { saveProfiles(); refreshUi(); tvStatus.text = "สถานะ: นำเข้าลิงก์ภายนอก $added รายการ" }
        else Toast.makeText(this, "ไม่พบลิงก์โปรโตคอลที่รองรับในคลิปบอร์ด", Toast.LENGTH_SHORT).show()
    }

    private fun refreshUi() {
        adapter.clear(); adapter.addAll(profiles.map { "${it.name}\n[${it.protocol}]" }); adapter.notifyDataSetChanged()
        if (selectedProfile == null && profiles.isNotEmpty()) { selectedProfile = profiles.first(); tvSelected.text = "โปรไฟล์ที่เลือก: ${selectedProfile!!.name}" }
    }

    private fun saveProfiles() {
        val arr = JSONArray()
        profiles.forEach { p -> arr.put(JSONObject().apply { put("rank", p.rank); put("name", p.name); put("protocol", p.protocol); put("role", p.role); put("uri", p.uri); put("isExternal", p.isExternal) }) }
        getSharedPreferences("master_vpn_prefs", Context.MODE_PRIVATE).edit().putString("saved", arr.toString()).apply()
    }

    private fun loadSavedProfiles() {
        val raw = getSharedPreferences("master_vpn_prefs", Context.MODE_PRIVATE).getString("saved", null) ?: return
        try {
            val arr = JSONArray(raw); profiles.clear()
            for (i in 0 until arr.length()) { val o = arr.getJSONObject(i); profiles.add(ProfileItem(o.getInt("rank"), o.getString("name"), o.getString("protocol"), o.getString("role"), o.getString("uri"), o.optBoolean("isExternal", false))) }
            refreshUi()
        } catch (_: Exception) {}
    }
}
"""
p = os.path.join(ROOT, "app/src/main/java/com/mastervpn/app/MainActivity.kt")
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, "w", encoding="utf-8") as f: f.write(code.lstrip("\n"))
print("[OK] ก้อน 2B สร้างเสร็จสมบูรณ์ พร้อม Push ขึ้น GitHub Build APK")
