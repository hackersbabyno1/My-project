package com.mastervpn.app
import android.app.NotificationChannel
import android.app.NotificationManager
import android.content.Intent
import android.net.VpnService
import android.os.Build
import android.util.Log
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
            Log.d("MasterVpnService", "starting singbox: " + sbBin.absolutePath + " uri=" + uri)
            singBoxProcess = ProcessBuilder(sbBin.absolutePath, "run", "-c", sbConf.absolutePath).directory(filesDir).redirectErrorStream(true).start()
            Thread { try { singBoxProcess?.inputStream?.bufferedReader()?.forEachLine { line -> Log.d("MasterVpnService", "sb: " + line) } } catch (_: Exception) {} }.start()
            val builder = Builder().setSession("MasterVPN").setMtu(1500).addAddress("198.18.0.1", 30).addDnsServer("1.1.1.1").addRoute("0.0.0.0", 0)
            try { builder.addDisallowedApplication(packageName) } catch (_: Exception) {}
            tunInterface = builder.establish() ?: throw IllegalStateException("TUN failed")
            val tproxy = File(filesDir, "tproxy.yml")
            tproxy.writeText("tunnel:\n  mtu: 1500\nsocks5:\n  port: 2080\n  address: 127.0.0.1\n  udp: 'udp'\nmisc:\n  task-stack-size: 81920\n")
            TProxyService.TProxyStartService(tproxy.absolutePath, tunInterface!!.fd)
            isRunning = true
        } catch (e: Exception) { Log.e("MasterVpnService", "startVpn error", e); stopVpn() }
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
