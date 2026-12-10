import os
ROOT = "/storage/emulated/0/Dev/master_vpn_app"
files = {
"app/src/main/java/com/mastervpn/app/MasterVpnService.kt": """package com.mastervpn.app
import android.app.NotificationChannel
import android.app.NotificationManager
import android.content.Intent
import android.net.VpnService
import android.os.Build
import android.os.ParcelFileDescriptor
import androidx.core.app.NotificationCompat
import hev.htproxy.TProxyService
import java.io.File

class MasterVpnService : VpnService() {
    companion object {
        const val ACTION_START = "com.mastervpn.app.START"
        const val ACTION_STOP = "com.mastervpn.app.STOP"
        const val EXTRA_URI = "extra_uri"
        const val EXTRA_NAME = "extra_name"
        @Volatile var isRunning = false
    }
    private var tunInterface: ParcelFileDescriptor? = null
    private var singBoxProcess: Process? = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action == ACTION_STOP) { stopVpn(); return START_NOT_STICKY }
        val uri = intent?.getStringExtra(EXTRA_URI) ?: return START_NOT_STICKY
        val name = intent.getStringExtra(EXTRA_NAME) ?: "Master VPN"
        startVpn(uri, name)
        return START_STICKY
    }

    private fun startVpn(uri: String, profileName: String) {
        stopVpnInternal()
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            getSystemService(NotificationManager::class.java)?.createNotificationChannel(NotificationChannel("master_vpn_ch", "Master VPN", NotificationManager.IMPORTANCE_LOW))
        }
        val noti = NotificationCompat.Builder(this, "master_vpn_ch").setContentTitle("Master VPN เชื่อมต่อแล้ว").setContentText("กำลังใช้งาน: $profileName").setSmallIcon(android.R.drawable.ic_lock_lock).setOngoing(true).build()
        startForeground(101, noti)
        try {
            val sbConf = File(filesDir, "singbox_config.json")
            sbConf.writeText(UriToSingBoxParser.buildFullSingBoxConfig(uri))
            val sbBin = File(applicationInfo.nativeLibraryDir, "libsingbox.so")
            singBoxProcess = ProcessBuilder(sbBin.absolutePath, "run", "-c", sbConf.absolutePath).directory(filesDir).redirectErrorStream(true).start()
            val builder = Builder().setSession("MasterVPN").setMtu(1500).addAddress("198.18.0.1", 30).addDnsServer("1.1.1.1").addRoute("0.0.0.0", 0)
            try { builder.addDisallowedApplication(packageName) } catch (_: Exception) {}
            tunInterface = builder.establish() ?: throw IllegalStateException("TUN failed")
            val tproxy = File(filesDir, "tproxy.yml")
            tproxy.writeText("tunnel:\\n  mtu: 1500\\nsocks5:\\n  port: 2080\\n  address: 127.0.0.1\\n  udp: 'udp'\\nmisc:\\n  task-stack-size: 81920\\n")
            TProxyService.TProxyStartService(tproxy.absolutePath, tunInterface!!.fd)
            isRunning = true
        } catch (e: Exception) { e.printStackTrace(); stopVpn() }
    }

    private fun stopVpnInternal() {
        isRunning = false
        try { TProxyService.TProxyStopService() } catch (_: Exception) {}
        try { singBoxProcess?.destroy() } catch (_: Exception) {}
        singBoxProcess = null
        try { tunInterface?.close() } catch (_: Exception) {}
        tunInterface = null
    }
    private fun stopVpn() { stopVpnInternal(); stopForeground(STOP_FOREGROUND_REMOVE); stopSelf() }
    override fun onDestroy() { stopVpnInternal(); super.onDestroy() }
}
""",
".github/workflows/build_apk.yml": """name: Build Master VPN APK
on:
  push:
    branches: [ main, master ]
  workflow_dispatch:
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with:
          java-version: '17'
          distribution: 'temurin'
      - uses: gradle/actions/setup-gradle@v3
        with:
          gradle-version: '8.5'
      - name: Fetch sing-box arm64 & hev-socks5-tunnel AAR
        run: |
          mkdir -p app/libs app/src/main/jniLibs/arm64-v8a /tmp/engines
          SB_URL=$(curl -s https://api.github.com/repos/SagerNet/sing-box/releases/latest | grep -oE 'https://[^"]+android-arm64\.tar\.gz' | head -n 1)
          curl -L "$SB_URL" -o /tmp/engines/sb.tar.gz
          tar -xzf /tmp/engines/sb.tar.gz -C /tmp/engines
          cp $(find /tmp/engines -type f -name "sing-box" | head -n 1) app/src/main/jniLibs/arm64-v8a/libsingbox.so
          chmod +x app/src/main/jniLibs/arm64-v8a/libsingbox.so
          AAR_URL=$(curl -s https://api.github.com/repos/heiher/hev-socks5-tunnel/releases/latest | grep -oE 'https://[^"]+\.aar' | head -n 1)
          curl -L "$AAR_URL" -o app/libs/hev-socks5-tunnel-android.aar
      - name: Build Debug APK
        run: gradle assembleDebug --no-daemon
      - uses: actions/upload-artifact@v4
        with:
          name: MasterVPN-APK
          path: app/build/outputs/apk/debug/app-debug.apk
"""
}
for rel, txt in files.items():
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f: f.write(txt.lstrip("\n"))
print("[OK] ก้อน 2A สร้างเสร็จแล้ว")
