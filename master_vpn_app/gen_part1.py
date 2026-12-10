import os
ROOT = "/storage/emulated/0/Dev/master_vpn_app"
files = {
".gitignore": "*.iml\n.gradle\n/local.properties\n/.idea\n.DS_Store\n/build\napp/build/\napp/libs/*.aar\napp/src/main/jniLibs/\n",
"settings.gradle": 'rootProject.name = "MasterVPN"\ninclude \':app\'\n',
"build.gradle": """buildscript {
    ext.kotlin_version = '1.9.22'
    repositories { google(); mavenCentral() }
    dependencies {
        classpath 'com.android.tools.build:gradle:8.2.2'
        classpath "org.jetbrains.kotlin:kotlin-gradle-plugin:$kotlin_version"
    }
}
allprojects { repositories { google(); mavenCentral() } }
""",
"gradle.properties": "org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8\nandroid.useAndroidX=true\nkotlin.code.style=official\nandroid.nonTransitiveRClass=true\n",
"app/build.gradle": """plugins {
    id 'com.android.application'
    id 'org.jetbrains.kotlin.android'
}
android {
    namespace 'com.mastervpn.app'
    compileSdk 34
    defaultConfig {
        applicationId "com.mastervpn.app"
        minSdk 29
        targetSdk 34
        versionCode 1
        versionName "1.0.0"
        ndk { abiFilters 'arm64-v8a' }
    }
    buildTypes { release { minifyEnabled false; signingConfig signingConfigs.debug } }
    compileOptions { sourceCompatibility JavaVersion.VERSION_17; targetCompatibility JavaVersion.VERSION_17 }
    kotlinOptions { jvmTarget = '17' }
    packaging { jniLibs { useLegacyPackaging = true } }
}
dependencies {
    implementation fileTree(dir: 'libs', include: ['*.jar', '*.aar'])
    implementation 'androidx.core:core-ktx:1.12.0'
    implementation 'androidx.appcompat:appcompat:1.6.1'
    implementation 'com.google.android.material:material:1.11.0'
    implementation 'org.jetbrains.kotlinx:kotlinx-coroutines-android:1.7.3'
}
""",
"app/src/main/AndroidManifest.xml": """<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">
    <uses-permission android:name="android.permission.INTERNET" />
    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE" />
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE_SPECIAL_USE" />
    <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />
    <application android:allowBackup="true" android:label="Master VPN" android:supportsRtl="true" android:usesCleartextTraffic="true" android:theme="@style/Theme.Material3.Dark.NoActionBar">
        <activity android:name=".MainActivity" android:exported="true">
            <intent-filter><action android:name="android.intent.action.MAIN" /><category android:name="android.intent.category.LAUNCHER" /></intent-filter>
        </activity>
        <service android:name=".MasterVpnService" android:permission="android.permission.BIND_VPN_SERVICE" android:foregroundServiceType="specialUse" android:exported="false">
            <intent-filter><action android:name="android.net.VpnService" /></intent-filter>
            <property android:name="android.app.PROPERTY_SPECIAL_USE_FGS_SUBTYPE" android:value="vpn" />
        </service>
    </application>
</manifest>
""",
"app/src/main/res/layout/activity_main.xml": """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android" android:layout_width="match_parent" android:layout_height="match_parent" android:orientation="vertical" android:background="#0F172A" android:padding="16dp">
    <TextView android:layout_width="match_parent" android:layout_height="wrap_content" android:text="MASTER VPN" android:textColor="#38BDF8" android:textSize="22sp" android:textStyle="bold" />
    <TextView android:id="@+id/tvSelectedProfile" android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="4dp" android:text="โปรไฟล์ที่เลือก: 1-VLESS-Main" android:textColor="#E2E8F0" android:textSize="14sp" />
    <Button android:id="@+id/btnConnect" android:layout_width="match_parent" android:layout_height="56dp" android:layout_marginTop="12dp" android:backgroundTint="#10B981" android:text="เชื่อมต่อ VPN (CONNECT)" android:textColor="#FFFFFF" android:textSize="16sp" android:textStyle="bold" />
    <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="10dp" android:orientation="horizontal">
        <Button android:id="@+id/btnSyncVps" android:layout_width="0dp" android:layout_height="46dp" android:layout_weight="1" android:layout_marginEnd="6dp" android:backgroundTint="#1E293B" android:text="ซิงก์ VPS (3000)" android:textColor="#38BDF8" />
        <Button android:id="@+id/btnPasteUri" android:layout_width="0dp" android:layout_height="46dp" android:layout_weight="1" android:layout_marginStart="6dp" android:backgroundTint="#1E293B" android:text="+ วางลิงก์ภายนอก" android:textColor="#FBBF24" />
    </LinearLayout>
    <TextView android:id="@+id/tvStatusLog" android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="8dp" android:text="สถานะ: พร้อมเชื่อมต่อ" android:textColor="#94A3B8" android:textSize="12sp" />
    <ListView android:id="@+id/listProfiles" android:layout_width="match_parent" android:layout_height="0dp" android:layout_weight="1" android:layout_marginTop="10dp" android:divider="#1E293B" android:dividerHeight="1dp" />
</LinearLayout>
""",
"app/src/main/java/com/mastervpn/app/ProfileItem.kt": """package com.mastervpn.app
data class ProfileItem(val rank: Int, val name: String, val protocol: String, val role: String, val uri: String, val isExternal: Boolean = false)
""",
"app/src/main/java/com/mastervpn/app/UriToSingBoxParser.kt": """package com.mastervpn.app
import android.net.Uri
import android.util.Base64
import org.json.JSONArray
import org.json.JSONObject
import java.net.URLDecoder

object UriToSingBoxParser {
    fun extractDisplayName(rawUri: String, idx: Int = 1): String {
        val t = rawUri.trim()
        if (t.startsWith("vmess://", true)) {
            return try { JSONObject(String(Base64.decode(t.substring(8), Base64.DEFAULT))).optString("ps").ifBlank { "VMess-$idx" } } catch (_: Exception) { "VMess-$idx" }
        }
        val h = t.indexOf('#')
        if (h != -1 && h + 1 < t.length) return try { URLDecoder.decode(t.substring(h + 1), "UTF-8") } catch (_: Exception) { t.substring(h + 1) }
        return "${t.substringBefore("://", "Node").uppercase()}-$idx"
    }

    fun buildFullSingBoxConfig(rawUri: String): String {
        val out = parseUriToOutbound(rawUri.trim())
        return JSONObject().apply {
            put("log", JSONObject().put("level", "warn"))
            put("dns", JSONObject().apply {
                put("servers", JSONArray().apply {
                    put(JSONObject().put("tag", "remote").put("address", "1.1.1.1").put("detour", "proxy"))
                    put(JSONObject().put("tag", "local").put("address", "223.5.5.5").put("detour", "direct"))
                })
                put("strategy", "ipv4_only")
            })
            put("inbounds", JSONArray().put(JSONObject().apply { put("type", "mixed"); put("tag", "mixed-in"); put("listen", "127.0.0.1"); put("listen_port", 2080); put("sniff", true) }))
            put("outbounds", JSONArray().apply { put(out); put(JSONObject().put("type", "direct").put("tag", "direct")); put(JSONObject().put("type", "dns").put("tag", "dns-out")) })
            put("route", JSONObject().apply {
                put("rules", JSONArray().apply { put(JSONObject().put("protocol", "dns").put("outbound", "dns-out")); put(JSONObject().put("ip_is_private", true).put("outbound", "direct")) })
                put("final", "proxy")
            })
        }.toString(2)
    }

    private fun parseUriToOutbound(raw: String): JSONObject {
        val l = raw.lowercase()
        return when {
            l.startsWith("vless://") -> parseVless(raw)
            l.startsWith("vmess://") -> parseVmess(raw)
            l.startsWith("trojan://") -> parseTrojan(raw)
            l.startsWith("ss://") -> parseSs(raw)
            l.startsWith("hysteria2://") || l.startsWith("hy2://") -> parseHy2(raw)
            l.startsWith("tuic://") -> parseTuic(raw)
            l.startsWith("wireguard://") -> parseWg(raw)
            l.startsWith("ssh://") -> parseSsh(raw)
            l.startsWith("socks5://") || l.startsWith("socks://") -> parseSocks(raw)
            else -> throw IllegalArgumentException("ไม่รองรับลิงก์นี้")
        }
    }

    private fun parseVless(raw: String): JSONObject {
        val u = Uri.parse(raw)
        return JSONObject().apply {
            put("type", "vless"); put("tag", "proxy"); put("server", u.host ?: ""); put("server_port", if (u.port > 0) u.port else 443); put("uuid", u.userInfo ?: "")
            val sec = u.getQueryParameter("security") ?: "none"
            if (sec == "tls" || sec == "reality") put("tls", JSONObject().apply { put("enabled", true); put("server_name", u.getQueryParameter("sni") ?: u.getQueryParameter("host") ?: u.host ?: ""); put("insecure", u.getQueryParameter("allowInsecure") == "1" || u.getQueryParameter("insecure") == "1") })
            if ((u.getQueryParameter("type") ?: "tcp") == "ws") put("transport", JSONObject().apply { put("type", "ws"); put("path", u.getQueryParameter("path") ?: "/"); u.getQueryParameter("host")?.takeIf { it.isNotBlank() }?.let { put("headers", JSONObject().put("Host", it)) } })
        }
    }

    private fun parseVmess(raw: String): JSONObject {
        val j = JSONObject(String(Base64.decode(raw.substring(8).trim(), Base64.DEFAULT)))
        return JSONObject().apply {
            put("type", "vmess"); put("tag", "proxy"); put("server", j.optString("add")); put("server_port", j.optString("port", "443").toIntOrNull() ?: 443); put("uuid", j.optString("id")); put("security", j.optString("scy", "auto")); put("alter_id", j.optString("aid", "0").toIntOrNull() ?: 0)
            if (j.optString("tls") == "tls") put("tls", JSONObject().apply { put("enabled", true); put("insecure", true); put("server_name", j.optString("sni").ifBlank { j.optString("host").ifBlank { j.optString("add") } }) })
            if (j.optString("net") == "ws") put("transport", JSONObject().apply { put("type", "ws"); put("path", j.optString("path", "/")); j.optString("host").takeIf { it.isNotBlank() }?.let { put("headers", JSONObject().put("Host", it)) } })
        }
    }

    private fun parseTrojan(raw: String): JSONObject {
        val u = Uri.parse(raw)
        return JSONObject().apply {
            put("type", "trojan"); put("tag", "proxy"); put("server", u.host ?: ""); put("server_port", if (u.port > 0) u.port else 443); put("password", u.userInfo ?: "")
            put("tls", JSONObject().apply { put("enabled", true); put("server_name", u.getQueryParameter("sni") ?: u.host ?: ""); put("insecure", u.getQueryParameter("allowInsecure") == "1" || u.getQueryParameter("insecure") == "1") })
        }
    }

    private fun parseSs(raw: String): JSONObject {
        val body = raw.substring(5).substringBefore('#'); val at = body.lastIndexOf('@')
        val cRaw = body.substring(0, at); val hp = body.substring(at + 1).substringBefore('?')
        val creds = if (cRaw.contains(':')) cRaw else String(Base64.decode(cRaw, Base64.URL_SAFE or Base64.NO_WRAP))
        return JSONObject().apply { put("type", "shadowsocks"); put("tag", "proxy"); put("server", hp.substringBefore(':')); put("server_port", hp.substringAfter(':').toIntOrNull() ?: 8388); put("method", creds.substringBefore(':')); put("password", creds.substringAfter(':')) }
    }

    private fun parseHy2(raw: String): JSONObject {
        val u = Uri.parse(raw.replaceFirst("hy2://", "hysteria2://", true))
        return JSONObject().apply {
            put("type", "hysteria2"); put("tag", "proxy"); put("server", u.host ?: ""); put("server_port", if (u.port > 0) u.port else 443); put("password", u.userInfo ?: "")
            put("tls", JSONObject().apply { put("enabled", true); put("server_name", u.getQueryParameter("sni") ?: u.host ?: ""); put("insecure", u.getQueryParameter("insecure") == "1" || u.getQueryParameter("allowInsecure") == "1") })
        }
    }

    private fun parseTuic(raw: String): JSONObject {
        val u = Uri.parse(raw); val ui = u.userInfo ?: ""; val uuid = ui.substringBefore(':')
        return JSONObject().apply {
            put("type", "tuic"); put("tag", "proxy"); put("server", u.host ?: ""); put("server_port", if (u.port > 0) u.port else 443); put("uuid", uuid); put("password", ui.substringAfter(':', uuid)); put("congestion_control", u.getQueryParameter("congestion_control") ?: "bbr")
            put("tls", JSONObject().apply { put("enabled", true); put("server_name", u.getQueryParameter("sni") ?: u.host ?: ""); put("insecure", u.getQueryParameter("insecure") == "1" || u.getQueryParameter("allow_insecure") == "1"); u.getQueryParameter("alpn")?.takeIf { it.isNotBlank() }?.let { put("alpn", JSONArray().put(it)) } })
        }
    }

    private fun parseWg(raw: String): JSONObject {
        val u = Uri.parse(raw)
        return JSONObject().apply { put("type", "wireguard"); put("tag", "proxy"); put("server", u.host ?: ""); put("server_port", if (u.port > 0) u.port else 51820); put("local_address", JSONArray().put(u.getQueryParameter("address") ?: "10.66.66.2/32")); put("private_key", URLDecoder.decode(u.userInfo ?: "", "UTF-8")); put("peer_public_key", URLDecoder.decode(u.getQueryParameter("publickey") ?: "", "UTF-8")); put("mtu", u.getQueryParameter("mtu")?.toIntOrNull() ?: 1420) }
    }

    private fun parseSsh(raw: String): JSONObject {
        val u = Uri.parse(raw); val ui = u.userInfo ?: ""
        return JSONObject().apply { put("type", "ssh"); put("tag", "proxy"); put("server", u.host ?: ""); put("server_port", if (u.port > 0) u.port else 22); put("user", ui.substringBefore(':')); put("password", ui.substringAfter(':', "")) }
    }

    private fun parseSocks(raw: String): JSONObject {
        val u = Uri.parse(raw); val ui = u.userInfo ?: ""
        return JSONObject().apply { put("type", "socks"); put("tag", "proxy"); put("server", u.host ?: ""); put("server_port", if (u.port > 0) u.port else 10808); put("version", "5"); if (ui.isNotBlank()) { put("username", ui.substringBefore(':')); put("password", ui.substringAfter(':', "")) } }
    }
}
"""
}
for rel, txt in files.items():
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f: f.write(txt.lstrip("\n"))
print("[OK] ชุดที่ 1 สร้างครบแล้ว")
