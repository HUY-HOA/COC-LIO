package com.coc.lio

import android.content.Context
import androidx.work.CoroutineWorker
import androidx.work.WorkerParameters

internal class CocNotificationSyncWorker(
    context: Context,
    params: WorkerParameters
) : CoroutineWorker(context, params) {
    override suspend fun doWork(): Result {
        if (CocCloudSessionStore.accessToken(applicationContext).isNullOrBlank()) {
            return Result.success()
        }
        return try {
            CocCloudApi.syncNotifications(applicationContext)
            Result.success()
        } catch (error: Exception) {
            val message = error.message.orEmpty()
            if (message.contains("401") || message.contains("403") ||
                message.contains("hết hạn", ignoreCase = true) ||
                message.contains("không hợp lệ", ignoreCase = true)
            ) Result.success() else Result.retry()
        }
    }
}
