package com.coc.lio

import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import android.os.Build
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.ContextCompat
import com.google.firebase.FirebaseApp
import com.google.firebase.FirebaseOptions
import com.google.firebase.messaging.FirebaseMessaging
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch
import kotlinx.coroutines.suspendCancellableCoroutine
import org.json.JSONObject
import kotlin.coroutines.resume

internal object CocPushManager {
    private const val PREFS = "coc_lio_fcm"
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    @Volatile private var syncingAccountId: String? = null

    fun initialize(context: Context) {
        if (!isConfigured()) return
        val appContext = context.applicationContext
        val existing = FirebaseApp.getApps(appContext)
            .firstOrNull { it.name == FirebaseApp.DEFAULT_APP_NAME }
        if (existing != null) return
        val options = FirebaseOptions.Builder()
            .setApplicationId(BuildConfig.FCM_ANDROID_APP_ID)
            .setApiKey(BuildConfig.FCM_API_KEY)
            .setProjectId(BuildConfig.FCM_PROJECT_ID)
            .setGcmSenderId(BuildConfig.FCM_SENDER_ID)
            .build()
        FirebaseApp.initializeApp(appContext, options)
    }

    private fun isConfigured(): Boolean =
        BuildConfig.FCM_ANDROID_APP_ID.isNotBlank() &&
            BuildConfig.FCM_API_KEY.isNotBlank() &&
            BuildConfig.FCM_PROJECT_ID.isNotBlank() &&
            BuildConfig.FCM_SENDER_ID.isNotBlank()

    private fun notificationsAllowed(context: Context): Boolean {
        if (Build.VERSION.SDK_INT >= 33 &&
            ContextCompat.checkSelfPermission(
                context,
                Manifest.permission.POST_NOTIFICATIONS
            ) != PackageManager.PERMISSION_GRANTED
        ) return false
        return NotificationManagerCompat.from(context).areNotificationsEnabled()
    }

    private suspend fun syncServerWatchlist(context: Context, accountId: String): Int? {
        val remote = try {
            CocCloudApi.listServerTrackedClans(context).optJSONArray("clans")
                ?: return null
        } catch (_: Exception) {
            return null
        }
        val remoteTags = mutableSetOf<String>()
        for (index in 0 until remote.length()) {
            val item = remote.optJSONObject(index) ?: continue
            val tag = "#" + item.optString("tag").trim().removePrefix("#").uppercase()
            if (tag == "#") continue
            remoteTags.add(tag)
            val name = item.optString("name").ifBlank { tag }
            if (CocTrackedClanStore.list(context).none { it.tag.equals(tag, ignoreCase = true) }) {
                CocTrackedClanStore.add(
                    context,
                    tag,
                    name,
                    JSONObject().put("tag", tag).put("name", name)
                )
            }
            CocTrackedClanStore.updateServerMetadata(
                context,
                tag,
                name,
                item.optLong("lastCheckedAt", 0L) * 1000L
            )
        }
        // The server list is authoritative. Do not upload old local-only entries here:
        // doing so could resurrect a Clan that the user removed on another device.
        return remoteTags.size
    }

    private suspend fun obtainToken(context: Context): String? {
        val app = FirebaseApp.getApps(context)
            .firstOrNull { it.name == FirebaseApp.DEFAULT_APP_NAME } ?: return null
        return suspendCancellableCoroutine { continuation ->
            FirebaseMessaging.getInstance(app).token
                .addOnSuccessListener { token ->
                    if (continuation.isActive) continuation.resume(token)
                }
                .addOnFailureListener {
                    if (continuation.isActive) continuation.resume(null)
                }
        }
    }

    private suspend fun registerTokenForCurrentAccount(context: Context, token: String) {
        if (token.isBlank() || !notificationsAllowed(context)) return
        val accountId = CocCloudSessionStore.cachedUserId(context).orEmpty()
        if (accountId.isBlank()) return
        val preferences = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        if (preferences.getString("registered_" + accountId, null) == token) return
        CocCloudApi.registerPushToken(context, token)
        preferences.edit().putString("registered_" + accountId, token).apply()
    }

    fun ensureRegistered(context: Context) {
        val appContext = context.applicationContext
        if (CocCloudSessionStore.accessToken(appContext).isNullOrBlank()) return
        if (CocCloudSessionStore.cachedMonitoringConsentVersion(appContext) != 1L) return
        val accountId = CocCloudSessionStore.cachedUserId(appContext).orEmpty()
        if (accountId.isBlank() || syncingAccountId == accountId) return

        scope.launch {
            syncingAccountId = accountId
            try {
                val serverTrackedCount = syncServerWatchlist(appContext, accountId) ?: return@launch
                if (serverTrackedCount == 0 || !isConfigured() || !notificationsAllowed(appContext)) {
                    unregisterSavedToken(appContext, accountId)
                    return@launch
                }
                initialize(appContext)
                FirebaseApp.getApps(appContext)
                    .firstOrNull { it.name == FirebaseApp.DEFAULT_APP_NAME }
                    ?.let { FirebaseMessaging.getInstance(it).isAutoInitEnabled = true }
                val token = obtainToken(appContext) ?: return@launch
                runCatching { registerTokenForCurrentAccount(appContext, token) }
            } finally {
                syncingAccountId = null
            }
        }
    }

    private suspend fun unregisterSavedToken(context: Context, accountId: String) {
        val appContext = context.applicationContext
        val preferences = appContext.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        val token = preferences.getString("registered_" + accountId, null)
        if (!token.isNullOrBlank() &&
            !CocCloudSessionStore.accessToken(appContext).isNullOrBlank()
        ) {
            runCatching { CocCloudApi.unregisterPushToken(appContext, token) }
        }
        FirebaseApp.getApps(appContext)
            .firstOrNull { it.name == FirebaseApp.DEFAULT_APP_NAME }
            ?.let { FirebaseMessaging.getInstance(it).isAutoInitEnabled = false }
        preferences.edit().remove("registered_" + accountId).apply()
    }

    fun onNewToken(context: Context, token: String) {
        val appContext = context.applicationContext
        if (token.isBlank() || CocCloudSessionStore.accessToken(appContext).isNullOrBlank()) return
        if (CocCloudSessionStore.cachedMonitoringConsentVersion(appContext) != 1L) return
        if (!isConfigured() || !notificationsAllowed(appContext)) return
        val accountId = CocCloudSessionStore.cachedUserId(appContext).orEmpty()
        if (accountId.isBlank() || syncingAccountId == accountId) return
        initialize(appContext)
        FirebaseApp.getApps(appContext)
            .firstOrNull { it.name == FirebaseApp.DEFAULT_APP_NAME }
            ?.let { FirebaseMessaging.getInstance(it).isAutoInitEnabled = true }
        scope.launch {
            syncingAccountId = accountId
            try {
                val serverTrackedCount = syncServerWatchlist(appContext, accountId) ?: return@launch
                if (serverTrackedCount == 0) {
                    unregisterSavedToken(appContext, accountId)
                    return@launch
                }
                runCatching { registerTokenForCurrentAccount(appContext, token) }
            } finally {
                syncingAccountId = null
            }
        }
    }

    suspend fun unregisterCurrentToken(context: Context) {
        val appContext = context.applicationContext
        val accountId = CocCloudSessionStore.cachedUserId(appContext).orEmpty()
        if (accountId.isBlank()) return
        if (isConfigured()) unregisterSavedToken(appContext, accountId)
        else {
            appContext.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
                .edit().remove("registered_" + accountId).apply()
        }
    }
}
