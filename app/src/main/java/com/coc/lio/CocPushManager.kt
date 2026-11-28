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
import kotlin.coroutines.resume

internal object CocPushManager {
    private const val PREFS = "coc_lio_fcm"
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    @Volatile private var syncedAccountId: String? = null

    fun initialize(context: Context) {
        if (!isConfigured()) return
        val appContext = context.applicationContext
        val defaultApp = FirebaseApp.getApps(appContext)
            .firstOrNull { it.name == FirebaseApp.DEFAULT_APP_NAME }
        if (defaultApp != null) return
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
            ContextCompat.checkSelfPermission(context, Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED
        ) return false
        return NotificationManagerCompat.from(context).areNotificationsEnabled()
    }

    fun ensureRegistered(context: Context) {
        val appContext = context.applicationContext
        if (CocCloudSessionStore.accessToken(appContext).isNullOrBlank()) return
        val accountId = CocCloudSessionStore.cachedUserId(appContext).orEmpty()
        if (accountId.isBlank()) return

        if (syncedAccountId != accountId) {
            syncedAccountId = accountId
            scope.launch {
                CocTrackedClanStore.list(appContext).forEach { clan ->
                    runCatching {
                        CocCloudApi.addTrackedClan(appContext, clan.tag, clan.name)
                    }
                }
            }
        }

        if (!isConfigured() || !notificationsAllowed(appContext)) return
        initialize(appContext)
        val firebaseApp = FirebaseApp.getApps(appContext)
            .firstOrNull { it.name == FirebaseApp.DEFAULT_APP_NAME } ?: return
        FirebaseMessaging.getInstance(firebaseApp).token
            .addOnSuccessListener { token ->
                if (token.isNullOrBlank()) return@addOnSuccessListener
                val preferences = appContext.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
                val key = "registered_" + accountId
                if (preferences.getString(key, null) == token) return@addOnSuccessListener
                scope.launch {
                    runCatching {
                        CocCloudApi.registerPushToken(appContext, token)
                        preferences.edit().putString(key, token).apply()
                    }
                }
            }
    }

    fun onNewToken(context: Context, token: String) {
        val appContext = context.applicationContext
        if (token.isBlank() || CocCloudSessionStore.accessToken(appContext).isNullOrBlank()) return
        if (CocTrackedClanStore.list(appContext).isEmpty()) return
        if (!isConfigured() || !notificationsAllowed(appContext)) return
        scope.launch {
            runCatching {
                CocCloudApi.registerPushToken(appContext, token)
                val accountId = CocCloudSessionStore.cachedUserId(appContext).orEmpty()
                appContext.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
                    .edit().putString("registered_" + accountId, token).apply()
            }
        }
    }

    suspend fun unregisterCurrentToken(context: Context) {
        val appContext = context.applicationContext
        if (!isConfigured() || CocCloudSessionStore.accessToken(appContext).isNullOrBlank()) return
        initialize(appContext)
        val firebaseApp = FirebaseApp.getApps(appContext)
            .firstOrNull { it.name == FirebaseApp.DEFAULT_APP_NAME } ?: return
        val token = suspendCancellableCoroutine<String?> { continuation ->
            FirebaseMessaging.getInstance(firebaseApp).token
                .addOnSuccessListener { value ->
                    if (continuation.isActive) continuation.resume(value)
                }
                .addOnFailureListener {
                    if (continuation.isActive) continuation.resume(null)
                }
        }
        if (!token.isNullOrBlank()) {
            runCatching { CocCloudApi.unregisterPushToken(appContext, token) }
        }
        val accountId = CocCloudSessionStore.cachedUserId(appContext).orEmpty()
        appContext.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            .edit().remove("registered_" + accountId).apply()
        syncedAccountId = null
    }
}
