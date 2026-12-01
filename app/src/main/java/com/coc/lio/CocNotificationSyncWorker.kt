package com.coc.lio

import android.content.Context
import androidx.work.CoroutineWorker
import androidx.work.WorkerParameters

/**
 * System notification delivery is disabled. This worker remains as a harmless
 * compatibility stub so previously persisted WorkManager requests can finish
 * without contacting the notification API or posting system alerts.
 */
internal class CocNotificationSyncWorker(
    context: Context,
    params: WorkerParameters
) : CoroutineWorker(context, params) {
    override suspend fun doWork(): Result = Result.success()
}
