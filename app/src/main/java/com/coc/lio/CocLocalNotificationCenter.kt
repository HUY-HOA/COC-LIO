package com.coc.lio

import android.content.Context

/**
 * User-wide policy: Android push/event notifications are disabled in COC-LIO.
 * Cloud notification records may remain available inside the app when loaded
 * interactively, but this class never posts a system notification.
 */
internal object CocLocalNotificationCenter {
    fun show(context: Context, id: String, title: String, body: String): Boolean = false
}
