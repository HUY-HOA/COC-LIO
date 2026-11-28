package com.coc.lio

import android.content.Context
import com.google.firebase.FirebaseApp
import com.google.firebase.FirebaseOptions
import com.google.firebase.messaging.FirebaseMessaging
import com.google.firebase.messaging.FirebaseMessagingService
import com.google.firebase.messaging.RemoteMessage
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch
import kotlinx.coroutines.suspendCancellableCoroutine
import java.security.MessageDigest
import kotlin.coroutines.resume
import kotlin.coroutines.resumeWithException

internal object CocPushRegistrar {
    private const val PREFS = "coc_lio_fcm_registration"
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)

    private fun isConfigured(): Boolean =
        BuildConfig.FCM_PROJECT_ID.isNotBlank() &&
            BuildConfig.FCM_APPLICATION_ID.isNotBlank() &&
            BuildConfig.FCM_API_KEY.isNotBlank() &&
            BuildConfig.FCM_SENDER_ID.isNotBlank()

    fun initialize(context: Context) {
        if (!isConfigured()) return
        runCatching {
            val appContext = context.applicationContext
            if (FirebaseApp.getApps(appContext).none { it.name == FirebaseApp.DEFAULT_APP_NAME }) {
                val options = FirebaseOptions.Builder()
                    .setProjectId(BuildConfig.FCM_PROJECT_ID)
                    .setApplicationId(BuildConfig.FCM_APPLICATION_ID)
                    .setApiKey(BuildConfig.FCM_API_KEY)
                    .setGcmSenderId(BuildConfig.FCM_SENDER_ID)
                    .build()
                FirebaseApp.initializeApp(appContext, options)
            }
        }
    }

    fun sync(context: Context) {
        val appContext = context.applicationContext
        if (!isConfigured() || CocCloudSessionStore.accessToken(appContext).isNullOrBlank()) return
        runCatching {
            FirebaseMessaging.getInstance(FirebaseApp.getInstance()).token
                .addOnSuccessListener { token -> register(appContext, token) }
        }
    }

    fun register(context: Context, token: String) {
        if (token.isBlank() || CocCloudSessionStore.accessToken(context).isNullOrBlank()) return
        val userId = CocCloudSessionStore.cachedUserId(context).orEmpty()
        val tokenHash = MessageDigest.getInstance("SHA-256")
            .digest(token.toByteArray(Charsets.UTF_8))
            .joinToString("") { "%02x".format(it) }
        val prefs = context.applicationContext.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        if (prefs.getString("user_id", null) == userId &&
            prefs.getString("token_hash", null) == tokenHash
        ) return

        scope.launch {
            runCatching {
                CocCloudApi.registerFcmToken(context.applicationContext, token)
            }.onSuccess {
                prefs.edit()
                    .putString("user_id", userId)
                    .putString("token_hash", tokenHash)
                    .apply()
            }
        }
    }

    suspend fun unregister(context: Context) {
        if (!isConfigured() || CocCloudSessionStore.accessToken(context).isNullOrBlank()) return
        val token = runCatching {
            suspendCancellableCoroutine { continuation ->
                FirebaseMessaging.getInstance(FirebaseApp.getInstance()).token
                    .addOnSuccessListener { value ->
                        if (continuation.isActive) continuation.resume(value)
                    }
                    .addOnFailureListener { error ->
                        if (continuation.isActive) continuation.resumeWithException(error)
                    }
            }
        }.getOrNull() ?: return
        runCatching { CocCloudApi.unregisterFcmToken(context, token) }
        context.applicationContext.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            .edit().remove("user_id").remove("token_hash").apply()
    }
}

class CocFirebaseMessagingService : FirebaseMessagingService() {
    override fun onNewToken(token: String) {
        super.onNewToken(token)
        CocPushRegistrar.register(applicationContext, token)
    }

    override fun onMessageReceived(message: RemoteMessage) {
        super.onMessageReceived(message)
        val data = message.data
        val id = data["id"]?.takeIf { it.isNotBlank() } ?: message.messageId ?: return
        val title = data["title"]?.takeIf { it.isNotBlank() } ?: "COC-LIO"
        val body = data["body"]?.takeIf { it.isNotBlank() } ?: return
        CocLocalNotificationCenter.show(applicationContext, id, title, body)
    }
}
