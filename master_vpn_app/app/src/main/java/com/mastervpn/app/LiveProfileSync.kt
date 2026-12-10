package com.mastervpn.app

import android.content.Context
import android.util.Log
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import java.io.BufferedReader
import java.io.InputStreamReader
import java.net.HttpURLConnection
import java.net.URL

object LiveProfileSync {
    private const val TAG = "LiveProfileSync"
    private const val PROFILES_URL = "http://162.35.47.89:3000/api/app/profiles"
    private const val PREFS_NAME = "master_vpn_live_profile"
    private const val KEY_RAW_JSON = "latest_profiles_json"
    private const val KEY_UPDATED_AT = "latest_profiles_ts"

    suspend fun syncNow(context: Context): String? = withContext(Dispatchers.IO) {
        try {
            val conn = (URL(PROFILES_URL).openConnection() as HttpURLConnection).apply {
                requestMethod = "GET"
                connectTimeout = 6000
                readTimeout = 6000
                useCaches = false
                setRequestProperty("Cache-Control", "no-cache, no-store, must-revalidate")
                setRequestProperty("Pragma", "no-cache")
            }
            val code = conn.responseCode
            if (code in 200..299) {
                val body = BufferedReader(InputStreamReader(conn.inputStream)).use { it.readText() }
                if (body.isNotBlank()) {
                    val nowMs = System.currentTimeMillis()
                    context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
                        .edit()
                        .putString(KEY_RAW_JSON, body)
                        .putLong(KEY_UPDATED_AT, nowMs)
                        .apply()
                    Log.i(TAG, "Synced live profiles bytes=${body.length} at=$nowMs")
                    conn.disconnect()
                    return@withContext body
                }
            }
            conn.disconnect()
            Log.w(TAG, "Live sync non-2xx code=$code")
        } catch (e: Exception) {
            Log.e(TAG, "Live sync failed: ${e.message}", e)
        }
        return@withContext null
    }
}
