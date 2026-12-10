package com.mastervpn.app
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
            put("log", JSONObject().put("level", "info"))
            put("dns", JSONObject().apply { put("servers", JSONArray().apply { put(JSONObject().put("tag", "remote").put("address", "https://1.1.1.1/dns-query").put("detour", "proxy")); put(JSONObject().put("tag", "local").put("address", "8.8.8.8").put("detour", "direct")) }); put("rules", JSONArray().apply { put(JSONObject().put("protocol", "dns").put("outbound", "dns-out")); put(JSONObject().put("domain_suffix", JSONArray().put("hackersbaby.whf.bz")).put("outbound", "direct")); put(JSONObject().put("ip_is_private", true); put("outbound", "direct")); put(JSONObject().put("ip_cidr", JSONArray().put("162.35.47.89/32")); put("outbound", "direct") })
                })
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
