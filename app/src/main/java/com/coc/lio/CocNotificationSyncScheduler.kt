package com.coc.lio

import android.content.Context
import androidx.work.WorkManager

/**
 * System notification delivery is disabled. Cancel any previously scheduled
 * background notification polling to avoid unnecessary network/API usage.
 */
internal object CocNotificationSyncScheduler {
    private const val ONE_TIME_WORK = "coc_lio_cloud_notification_sync_once"
    private const val PERIODIC_WORK = "coc_lio_cloud_notification_sync_periodic"

    fun schedule(context: Context) {
        cancel(context)
    }

    fun cancel(context: Context) {
        WorkManager.getInstance(context.applicationContext).cancelUniqueWork(ONE_TIME_WORK)
        WorkManager.getInstance(context.applicationContext).cancelUniqueWork(PERIODIC_WORK)
    }
}
