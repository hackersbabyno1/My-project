package com.mastervpn.app

import android.app.Activity
import android.content.Context
import android.content.Intent
import android.net.VpnService
import android.os.Bundle
import android.view.View
import android.view.inputmethod.EditorInfo
import android.webkit.HttpAuthHandler
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.Button
import android.widget.EditText
import android.widget.TextView
import android.widget.Toast
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.io.OutputStreamWriter
import java.net.HttpURLConnection
import java.net.URL

class MainActivity : AppCompatActivity() {
    private val homeUrl = "http://162.35.47.89:3000/"
    private val baseOrigin = "http://162.35.47.89:3000"
    private val adminUser = "admin"
    private val adminPass = "@#$&!?"
    private val profilesApi = "http://162.35.47.89:3000/api/app/profiles"
    private var defaultUri: String = ""
    private var defaultName: String = "#1 VLESS - ตัวหลัก (Default)"
    private var isPanelExpanded: Boolean = true
    private lateinit var webView: WebView
    private lateinit var etUrlBar: EditText
    private lateinit var etBotCmd: EditText
    private lateinit var tvWsLog: TextView
    private lateinit var panelWsBot: View
    private lateinit var btnConnect: Button
    private lateinit var btnPasteUri: Button
    private lateinit var btnTogglePanel: Button
    private lateinit var btnCheckWs: Button
    private lateinit var btnStartWs: Button
    private lateinit var btnStopWs: Button
    private lateinit var btnSendBotCmd: Button

    private val vpnPermLauncher = registerForActivityResult(ActivityResultContracts.StartActivityForResult()) { res ->
        if (res.resultCode == Activity.RESULT_OK) startVpn() else Toast.makeText(this, "กรุณาอนุญาตสิทธิ์ VPN ก่อน", Toast.LENGTH_SHORT).show()
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        webView = findViewById(R.id.webView3000)
        etUrlBar = findViewById(R.id.etUrlBar)
        etBotCmd = findViewById(R.id.etBotCmd)
        tvWsLog = findViewById(R.id.tvWsLog)
        panelWsBot = findViewById(R.id.panelWsBot)
        btnConnect = findViewById(R.id.btnConnect)
        btnPasteUri = findViewById(R.id.btnPasteUri)
        btnTogglePanel = findViewById(R.id.btnTogglePanel)
        btnCheckWs = findViewById(R.id.btnCheckWs)
        btnStartWs = findViewById(R.id.btnStartWs)
        btnStopWs = findViewById(R.id.btnStopWs)
        btnSendBotCmd = findViewById(R.id.btnSendBotCmd)

        webView.settings.apply {
            javaScriptEnabled = true
            domStorageEnabled = true
            loadWithOverviewMode = true
            useWideViewPort = true
        }
        webView.webChromeClient = WebChromeClient()
        webView.webViewClient = object : WebViewClient() {
            override fun shouldOverrideUrlLoading(view: WebView?, request: WebResourceRequest?): Boolean {
                val target = request?.url?.toString() ?: return false
                if (target.startsWith("https://162.35.47.89/") || target == "https://162.35.47.89") {
                    view?.stopLoading()
                    view?.loadUrl(homeUrl)
                    return true
                }
                return false
            }

            override fun onReceivedHttpAuthRequest(
                view: WebView?,
                handler: HttpAuthHandler?,
                host: String?,
                realm: String?
            ) {
                if (handler != null) {
                    runOnUiThread {
                        etUrlBar.setText("ยืนยันตัวตนแอดมินอัตโนมัติ (${host ?: "3000"})...")
                    }
                    handler.proceed(adminUser, adminPass)
                } else {
                    super.onReceivedHttpAuthRequest(view, handler, host, realm)
                }
            }

            override fun onPageFinished(view: WebView?, url: String?) {
                val current = url ?: homeUrl
                if (!etUrlBar.hasFocus()) {
                    etUrlBar.setText(current)
                }
            }
        }
        webView.loadUrl(homeUrl)
        loadSavedDefaultProfile()
        fetchDefaultProfile()

        btnTogglePanel.setOnClickListener {
            isPanelExpanded = !isPanelExpanded
            panelWsBot.visibility = if (isPanelExpanded) View.VISIBLE else View.GONE
            btnTogglePanel.text = if (isPanelExpanded) "ยุบ" else "ขยาย"
        }

        etUrlBar.setOnEditorActionListener { _, actionId, _ ->
            if (actionId == EditorInfo.IME_ACTION_GO || actionId == EditorInfo.IME_ACTION_DONE || actionId == EditorInfo.IME_ACTION_SEND || actionId == EditorInfo.IME_NULL) {
                openTypedUrl()
                true
            } else {
                false
            }
        }

        etBotCmd.setOnEditorActionListener { _, actionId, _ ->
            if (actionId == EditorInfo.IME_ACTION_SEND || actionId == EditorInfo.IME_ACTION_DONE || actionId == EditorInfo.IME_ACTION_GO || actionId == EditorInfo.IME_NULL) {
                sendBotCommand()
                true
            } else {
                false
            }
        }

        btnSendBotCmd.setOnClickListener { sendBotCommand() }

        btnConnect.setOnClickListener {
            if (MasterVpnService.isRunning) {
                startService(Intent(this, MasterVpnService::class.java).apply { action = MasterVpnService.ACTION_STOP })
                updateBtn(false)
                Toast.makeText(this, "ตัดการเชื่อมต่อ VPN แล้ว", Toast.LENGTH_SHORT).show()
            } else {
                val prep = VpnService.prepare(this)
                if (prep != null) vpnPermLauncher.launch(prep) else startVpn()
            }
        }

        btnPasteUri.setOnClickListener {
            showPasteProtocolDialog()
        }

        btnCheckWs.setOnClickListener { callWsEndpoint("/api/ws/status", "เช็กสถานะ WS") }
        btnStartWs.setOnClickListener { callWsEndpoint("/api/ws/start", "เปิดรัน WS") }
        btnStopWs.setOnClickListener { callWsEndpoint("/api/ws/stop", "หยุด WS") }
    }

    private fun sendBotCommand() {
        val cmdText = etBotCmd.text.toString().trim()
        if (cmdText.isBlank()) {
            Toast.makeText(this, "ยังไม่ได้พิมพ์คำสั่งถึงบอท", Toast.LENGTH_SHORT).show()
            return
        }
        etBotCmd.text.clear()
        etBotCmd.clearFocus()
        tvWsLog.text = "กำลังส่งคำสั่งถึงบอท: $cmdText"
        CoroutineScope(Dispatchers.IO).launch {
            try {
                val conn = (URL("$baseOrigin/api/bot/command").openConnection() as HttpURLConnection).apply {
                    connectTimeout = 7000
                    readTimeout = 7000
                    requestMethod = "POST"
                    doOutput = true
                    setRequestProperty("Content-Type", "application/json; charset=utf-8")
                }
                val payload = JSONObject().put("cmd", cmdText).toString()
                OutputStreamWriter(conn.outputStream, Charsets.UTF_8).use { it.write(payload) }
                val body = conn.inputStream.bufferedReader().readText()
                withContext(Dispatchers.Main) {
                    tvWsLog.text = "[ส่งคำสั่ง: $cmdText] HTTP ${conn.responseCode}\n$body"
                }
            } catch (e: Exception) {
                withContext(Dispatchers.Main) {
                    tvWsLog.text = "[ส่งคำสั่ง: $cmdText] ส่งไม่สำเร็จ: ${e.message}"
                }
            }
        }
    }

    private fun callWsEndpoint(path: String, label: String) {
        tvWsLog.text = "กำลัง$label ($baseOrigin$path)..."
        CoroutineScope(Dispatchers.IO).launch {
            try {
                val conn = (URL("$baseOrigin$path").openConnection() as HttpURLConnection).apply {
                    connectTimeout = 7000
                    readTimeout = 7000
                    requestMethod = if (path.endsWith("/status")) "GET" else "POST"
                }
                val body = conn.inputStream.bufferedReader().readText()
                withContext(Dispatchers.Main) {
                    tvWsLog.text = "[$label] HTTP ${conn.responseCode}\n$body"
                }
            } catch (e: Exception) {
                withContext(Dispatchers.Main) {
                    tvWsLog.text = "[$label] เรียก $path ไม่สำเร็จ: ${e.message}"
                }
            }
        }
    }

    private fun openTypedUrl() {
        val raw = etUrlBar.text.toString().trim()
        if (raw.isBlank()) return
        val normalized = when {
            raw.startsWith("http://") || raw.startsWith("https://") -> raw
            raw.startsWith("/") -> "$baseOrigin$raw"
            else -> "$baseOrigin/${raw.removePrefix("/")}"
        }
        etUrlBar.clearFocus()
        webView.stopLoading()
        webView.loadUrl(normalized)
    }

    private fun showPasteProtocolDialog() {
        val input = EditText(this).apply {
            hint = "วางลิงก์โปรโตคอล เช่น vless://, vmess://, trojan://, ss://, hy2://"
            setSingleLine(false)
            minLines = 2
            maxLines = 4
        }
        AlertDialog.Builder(this)
            .setTitle("วางโปรโตคอลภายนอก")
            .setView(input)
            .setPositiveButton("เชื่อมทันที") { _, _ ->
                val raw = input.text.toString().trim()
                if (raw.isBlank()) {
                    Toast.makeText(this, "ยังไม่ได้วางลิงก์โปรโตคอล", Toast.LENGTH_SHORT).show()
                    return@setPositiveButton
                }
                val name = UriToSingBoxParser.extractDisplayName(raw, 1)
                defaultUri = raw
                defaultName = name
                getSharedPreferences("master_vpn_wv", Context.MODE_PRIVATE)
                    .edit().putString("uri", raw).putString("name", name).apply()
                val prep = VpnService.prepare(this)
                if (prep != null) vpnPermLauncher.launch(prep) else startVpn()
            }
            .setNegativeButton("ยกเลิก", null)
            .show()
    }

    override fun onResume() {
        super.onResume()
        updateBtn(MasterVpnService.isRunning)
        refreshLiveProfile(autoStartAfterFetch = false, showToastOnFail = false)
    }

    private fun updateBtn(on: Boolean) {
        btnConnect.text = if (on) "ตัด VPN" else "เชื่อม VPN"
        btnConnect.setBackgroundColor(if (on) 0xFFEF4444.toInt() else 0xFF10B981.toInt())
    }

    private fun startVpn() {
        Toast.makeText(this, "กำลังอัปเดตคีย์สดจาก VPS พอร์ต 3000...", Toast.LENGTH_SHORT).show()
        refreshLiveProfile(autoStartAfterFetch = true, showToastOnFail = true)
    }

    private fun launchVpnServiceNow() {
        if (defaultUri.isBlank()) {
            Toast.makeText(this, "ไม่พบโปรไฟล์ VPN จากพอร์ต 3000", Toast.LENGTH_SHORT).show()
            return
        }
        startService(Intent(this, MasterVpnService::class.java).apply {
            action = MasterVpnService.ACTION_START
            putExtra(MasterVpnService.EXTRA_URI, defaultUri)
            putExtra(MasterVpnService.EXTRA_NAME, defaultName)
        })
        updateBtn(true)
        Toast.makeText(this, "เชื่อมต่อ $defaultName แล้ว", Toast.LENGTH_SHORT).show()
    }

    private fun fetchDefaultProfile() {
        refreshLiveProfile(autoStartAfterFetch = false, showToastOnFail = false)
    }

    private fun refreshLiveProfile(autoStartAfterFetch: Boolean, showToastOnFail: Boolean) {
        CoroutineScope(Dispatchers.IO).launch {
            try {
                val raw = LiveProfileSync.syncNow(this@MainActivity)
                if (!raw.isNullOrBlank()) {
                    val arr = JSONObject(raw).getJSONArray("profiles")
                    if (arr.length() > 0) {
                        val first = arr.getJSONObject(0)
                        val uri = first.optString("uri", "")
                        val name = "#${first.optInt("rank", 1)} ${first.optString("protocol", "VLESS")} - ${first.optString("role", "Default")}"
                        if (uri.isNotBlank()) {
                            getSharedPreferences("master_vpn_wv", Context.MODE_PRIVATE)
                                .edit().putString("uri", uri).putString("name", name).apply()
                            withContext(Dispatchers.Main) {
                                defaultUri = uri
                                defaultName = name
                                if (autoStartAfterFetch) launchVpnServiceNow()
                            }
                            return@launch
                        }
                    }
                }
                withContext(Dispatchers.Main) {
                    if (autoStartAfterFetch && defaultUri.isNotBlank()) {
                        if (showToastOnFail) Toast.makeText(this@MainActivity, "ดึงคีย์สดไม่สำเร็จ ใช้คีย์ล่าสุดที่มีอยู่", Toast.LENGTH_SHORT).show()
                        launchVpnServiceNow()
                    } else if (showToastOnFail) {
                        Toast.makeText(this@MainActivity, "ดึงโปรไฟล์จากพอร์ต 3000 ไม่สำเร็จ", Toast.LENGTH_SHORT).show()
                    }
                }
            } catch (e: Exception) {
                withContext(Dispatchers.Main) {
                    if (autoStartAfterFetch && defaultUri.isNotBlank()) {
                        if (showToastOnFail) Toast.makeText(this@MainActivity, "ดึงคีย์สดไม่สำเร็จ: ${e.message}", Toast.LENGTH_SHORT).show()
                        launchVpnServiceNow()
                    } else if (showToastOnFail) {
                        Toast.makeText(this@MainActivity, "ดึงโปรไฟล์ล้มเหลว: ${e.message}", Toast.LENGTH_SHORT).show()
                    }
                }
            }
        }
    }

    private fun loadSavedDefaultProfile() {
        val prefs = getSharedPreferences("master_vpn_wv", Context.MODE_PRIVATE)
        defaultUri = prefs.getString("uri", "") ?: ""
        defaultName = prefs.getString("name", "#1 VLESS - ตัวหลัก (Default)") ?: "#1 VLESS - ตัวหลัก (Default)"
    }
}
