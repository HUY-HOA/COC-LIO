package com.coc.lio

import android.app.NotificationChannel
import android.app.NotificationManager
import android.Manifest
import android.content.pm.PackageManager
import android.content.Context
import android.os.Build
import androidx.core.content.ContextCompat
import androidx.core.app.NotificationManagerCompat
import com.google.firebase.FirebaseApp
import com.google.firebase.FirebaseOptions
import com.google.firebase.messaging.FirebaseMessaging
import com.google.firebase.messaging.FirebaseMessagingService
import com.google.firebase.messaging.RemoteMessage
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch

internal object CocFcmRegistration {
    private const val PREFS = "coc_lio_fcm"
    private const val TOKEN_KEY = "registration_token"
    private val ioScope = CoroutineScope(SupervisorJob() + Dispatchers.IO)

    fun initialize(context: Context) {
        createTrackingChannel(context)
        // Do not initialize Firebase or create a push token before the user has accepted
        // the current account-data notice and enabled Android notifications.
        if (CocCloudSessionStore.accessToken(context).isNullOrBlank()) return
        if (CocCloudSessionStore.cachedConsentVersion(context) != AccountPrivacyConsent.REQUIRED_ACCOUNT_DATA_VERSION) return
        if (!canPostNotifications(context)) {
            ioScope.launch { runCatching { unregisterCurrentDevice(context.applicationContext) } }
            return
        }
        if (!initializeFirebaseApp(context)) return
        FirebaseMessaging.getInstance().token
            .addOnSuccessListener { token -> persistAndRegister(context, token) }
    }

    private fun initializeFirebaseApp(context: Context): Boolean {
        val options = FirebaseOptions.Builder()
            .setApiKey(BuildConfig.FIREBASE_API_KEY)
            .setApplicationId(BuildConfig.FIREBASE_APP_ID)
            .setProjectId(BuildConfig.FIREBASE_PROJECT_ID)
            .setGcmSenderId(BuildConfig.FIREBASE_SENDER_ID)
            .build()
        if (
            BuildConfig.FIREBASE_API_KEY.isBlank() ||
            BuildConfig.FIREBASE_APP_ID.isBlank() ||
            BuildConfig.FIREBASE_PROJECT_ID.isBlank() ||
            BuildConfig.FIREBASE_SENDER_ID.isBlank()
        ) return false
        return runCatching {
            FirebaseApp.getInstance()
        }.isSuccess || runCatching {
            FirebaseApp.initializeApp(context.applicationContext, options) != null
        }.getOrDefault(false)
    }

    fun persistAndRegister(context: Context, token: String) {
        if (token.isBlank()) return
        if (CocCloudSessionStore.accessToken(context).isNullOrBlank()) return
        if (CocCloudSessionStore.cachedConsentVersion(context) != AccountPrivacyConsent.REQUIRED_ACCOUNT_DATA_VERSION) return
        if (!canPostNotifications(context)) {
            ioScope.launch {
                runCatching { CocCloudApi.unregisterPushDevice(context.applicationContext, token) }
            }
            return
        }
        context.applicationContext.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            .edit().putString(TOKEN_KEY, token).apply()
        if (!canPostNotifications(context)) {
            ioScope.launch {
                runCatching { CocCloudApi.unregisterPushDevice(context.applicationContext, token) }
            }
            return
        }
        ioScope.launch {
            runCatching { CocCloudApi.registerPushDevice(context.applicationContext, token) }
        }
    }

    private fun canPostNotifications(context: Context): Boolean {
        if (
            Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU &&
            ContextCompat.checkSelfPermission(context, Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED
        ) return false
        if (!NotificationManagerCompat.from(context).areNotificationsEnabled()) return false
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val manager = context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
            if (manager.getNotificationChannel("coc_lio_tracking")?.importance == NotificationManager.IMPORTANCE_NONE) {
                return false
            }
        }
        return true
    }

    fun registerStoredToken(context: Context) {
        if (CocCloudSessionStore.accessToken(context).isNullOrBlank()) return
        if (CocCloudSessionStore.cachedConsentVersion(context) != AccountPrivacyConsent.REQUIRED_ACCOUNT_DATA_VERSION) return
        if (!canPostNotifications(context)) {
            ioScope.launch { runCatching { unregisterCurrentDevice(context.applicationContext) } }
            return
        }
        if (!initializeFirebaseApp(context)) return
        FirebaseMessaging.getInstance().token
            .addOnSuccessListener { token -> persistAndRegister(context, token) }
    }

    suspend fun unregisterCurrentDevice(context: Context) {
        val prefs = context.applicationContext.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        val token = prefs.getString(TOKEN_KEY, null).orEmpty()
        if (token.isNotBlank() && !CocCloudSessionStore.accessToken(context).isNullOrBlank()) {
            CocCloudApi.unregisterPushDevice(context, token)
        }
        prefs.edit().remove(TOKEN_KEY).apply()
    }

    private fun createTrackingChannel(context: Context) {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return
        val manager = context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        if (manager.getNotificationChannel("coc_lio_tracking") == null) {
            manager.createNotificationChannel(
                NotificationChannel(
                    "coc_lio_tracking",
                    "Theo dõi Clash of Clans",
                    NotificationManager.IMPORTANCE_HIGH
                ).apply {
                    description = "Thông báo khi hồ sơ người chơi hoặc bang hội được theo dõi thay đổi."
                }
            )
        }
    }
}

class CocFcmMessagingService : FirebaseMessagingService() {
    override fun onNewToken(token: String) {
        CocFcmRegistration.persistAndRegister(applicationContext, token)
    }

    override fun onMessageReceived(message: RemoteMessage) {
        if (
            CocCloudSessionStore.accessToken(applicationContext).isNullOrBlank() ||
            CocCloudSessionStore.cachedConsentVersion(applicationContext) != AccountPrivacyConsent.REQUIRED_ACCOUNT_DATA_VERSION
        ) return
        val title = message.notification?.title
            ?: message.data["title"]
            ?: "COC-LIO"
        val body = message.notification?.body
            ?: message.data["body"]
            ?: "Dữ liệu Clash of Clans đang theo dõi đã thay đổi."
        val id = message.data["notificationId"]
            ?: message.messageId
            ?: "fcm-" + System.currentTimeMillis()
        val displayed = CocLocalNotificationCenter.show(
            applicationContext,
            id,
            title,
            body,
            channelId = "coc_lio_tracking"
        )
        if (displayed) {
            CoroutineScope(SupervisorJob() + Dispatchers.IO).launch {
                runCatching { CocCloudApi.markNotificationRead(applicationContext, id) }
            }
        }
    }
}
