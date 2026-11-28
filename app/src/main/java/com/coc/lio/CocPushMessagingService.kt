package com.coc.lio

import com.google.firebase.messaging.FirebaseMessagingService
import com.google.firebase.messaging.RemoteMessage

class CocPushMessagingService : FirebaseMessagingService() {
    override fun onNewToken(token: String) {
        super.onNewToken(token)
        CocPushManager.onNewToken(applicationContext, token)
    }

    override fun onMessageReceived(message: RemoteMessage) {
        super.onMessageReceived(message)
        val data = message.data
        val notificationId = data["notificationId"].orEmpty()
        if (notificationId.isBlank()) return
        val title = data["title"].orEmpty().ifBlank { "COC-LIO" }
        val body = data["body"].orEmpty()
        CocLocalNotificationCenter.show(applicationContext, notificationId, title, body)
    }
}
