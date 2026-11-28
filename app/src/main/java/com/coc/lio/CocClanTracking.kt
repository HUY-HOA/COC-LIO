package com.coc.lio

import android.content.Context
import androidx.work.BackoffPolicy
import androidx.work.Constraints
import androidx.work.CoroutineWorker
import androidx.work.ExistingPeriodicWorkPolicy
import androidx.work.ExistingWorkPolicy
import androidx.work.NetworkType
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.PeriodicWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.WorkerParameters
import org.json.JSONArray
import org.json.JSONObject
import java.util.concurrent.TimeUnit

internal data class CocTrackedClan(
    val tag: String,
    val name: String,
    val snapshot: JSONObject,
    val lastCheckedAt: Long
)

internal object CocTrackedClanStore {
    private const val PREFS = "coc_lio_clan_tracking"
    private const val MAX_TRACKED = 20

    private fun profileKey(context: Context): String {
        val identity = CocCloudSessionStore.cachedUserId(context)
            ?: CocCloudSessionStore.cachedEmail(context)
            ?: "no-account"
        return identity.trim().replace(Regex("[^A-Za-z0-9_-]"), "_").take(90).ifBlank { "no-account" }
    }

    private fun storageKey(context: Context) = "tracked_" + profileKey(context)

    private fun normalizeTag(tag: String): String = tag.trim().removePrefix("#").uppercase().let { if (it.isBlank()) "" else "#$it" }

    fun list(context: Context): List<CocTrackedClan> {
        val raw = context.applicationContext
            .getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            .getString(storageKey(context), null) ?: return emptyList()
        return runCatching {
            val array = JSONArray(raw)
            buildList {
                for (index in 0 until array.length()) {
                    val item = array.optJSONObject(index) ?: continue
                    val tag = normalizeTag(item.optString("tag"))
                    if (tag.isBlank()) continue
                    add(
                        CocTrackedClan(
                            tag = tag,
                            name = item.optString("name").ifBlank { tag },
                            snapshot = item.optJSONObject("snapshot") ?: JSONObject(),
                            lastCheckedAt = item.optLong("lastCheckedAt", 0L)
                        )
                    )
                }
            }.take(MAX_TRACKED)
        }.getOrDefault(emptyList())
    }

    private fun write(context: Context, items: List<CocTrackedClan>) {
        val array = JSONArray()
        items.take(MAX_TRACKED).forEach { item ->
            array.put(
                JSONObject()
                    .put("tag", item.tag)
                    .put("name", item.name)
                    .put("snapshot", item.snapshot)
                    .put("lastCheckedAt", item.lastCheckedAt)
            )
        }
        context.applicationContext.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            .edit().putString(storageKey(context), array.toString()).apply()
        if (items.isEmpty()) CocClanTrackingScheduler.cancel(context)
    }

    fun add(context: Context, tag: String, name: String, snapshot: JSONObject): Boolean {
        val normalized = normalizeTag(tag)
        if (normalized.isBlank()) return false
        val existing = list(context).toMutableList()
        val index = existing.indexOfFirst { it.tag == normalized }
        val item = CocTrackedClan(normalized, name.ifBlank { normalized }, JSONObject(snapshot.toString()), System.currentTimeMillis())
        if (index >= 0) {
            existing[index] = item
        } else {
            if (existing.size >= MAX_TRACKED) return false
            existing.add(0, item)
        }
        write(context, existing)
        return true
    }

    fun updateSnapshot(context: Context, tag: String, data: JSONObject) {
        val items = list(context).toMutableList()
        val index = items.indexOfFirst { normalizeTag(it.tag) == normalizeTag(tag) }
        if (index < 0) return
        val old = items[index]
        items[index] = old.copy(
            name = data.optString("name").ifBlank { old.name },
            snapshot = JSONObject(data.toString()),
            lastCheckedAt = System.currentTimeMillis()
        )
        write(context, items)
    }

    fun updateServerMetadata(context: Context, tag: String, name: String, lastCheckedAt: Long) {
        val items = list(context).toMutableList()
        val index = items.indexOfFirst { normalizeTag(it.tag) == normalizeTag(tag) }
        if (index < 0) return
        val old = items[index]
        items[index] = old.copy(
            name = name.ifBlank { old.name },
            lastCheckedAt = lastCheckedAt
        )
        write(context, items)
    }

    fun remove(context: Context, tag: String) {
        write(context, list(context).filterNot { it.tag.equals(tag, ignoreCase = true) })
    }

    fun updateLastChecked(context: Context, tag: String, checkedAtMillis: Long) {
        if (checkedAtMillis <= 0L) return
        val items = list(context).toMutableList()
        val index = items.indexOfFirst { normalizeTag(it.tag) == normalizeTag(tag) }
        if (index < 0) return
        val old = items[index]
        if (checkedAtMillis <= old.lastCheckedAt) return
        items[index] = old.copy(lastCheckedAt = checkedAtMillis)
        write(context, items)
    }

    fun changedFields(previous: JSONObject, current: JSONObject): List<String> {
        val fields = listOf(
            "clanLevel", "members", "clanPoints", "clanBuilderBasePoints",
            "warWins", "warLosses", "warTies", "warFrequency",
            "isWarLogPublic", "requiredTrophies", "requiredTownhallLevel",
            "type", "description", "capitalPoints"
        )
        return fields.mapNotNull { key ->
            val oldValue = if (previous.has(key) && !previous.isNull(key)) previous.opt(key).toString() else ""
            val newValue = if (current.has(key) && !current.isNull(key)) current.opt(key).toString() else ""
            if (oldValue == newValue) null else {
                val label = when (key) {
                    "clanLevel" -> "Cấp hội"
                    "members" -> "Số thành viên"
                    "clanPoints" -> "Điểm hội"
                    "clanBuilderBasePoints" -> "Điểm Builder Base"
                    "warWins" -> "Số trận thắng"
                    "warLosses" -> "Số trận thua"
                    "warTies" -> "Số trận hòa"
                    "warFrequency" -> "Tần suất War"
                    "isWarLogPublic" -> "Trạng thái War Log"
                    "requiredTrophies" -> "Cúp yêu cầu"
                    "requiredTownhallLevel" -> "Nhà chính yêu cầu"
                    "type" -> "Loại hội"
                    "description" -> "Mô tả"
                    "capitalPoints" -> "Điểm Thủ đô"
                    else -> key
                }
                "$label: ${oldValue.ifBlank { "—" }} → ${newValue.ifBlank { "—" }}"
            }
        }
    }
}

internal object CocClanTrackingScheduler {
    private const val ONE_TIME_WORK = "coc_lio_clan_tracking_once"
    private const val PERIODIC_WORK = "coc_lio_clan_tracking_periodic"

    fun schedule(context: Context) {
        if (CocCloudSessionStore.accessToken(context).isNullOrBlank()) return
        if (CocTrackedClanStore.list(context).isEmpty()) return
        val app = context.applicationContext
        val constraints = Constraints.Builder()
            .setRequiredNetworkType(NetworkType.CONNECTED)
            .build()
        val manager = WorkManager.getInstance(app)
        val once = OneTimeWorkRequestBuilder<CocClanTrackingWorker>()
            .setConstraints(constraints)
            .setBackoffCriteria(BackoffPolicy.EXPONENTIAL, 30, TimeUnit.SECONDS)
            .build()
        manager.enqueueUniqueWork(ONE_TIME_WORK, ExistingWorkPolicy.KEEP, once)

        // Best-effort background checks, intentionally less frequent than the API rate-limit window.
        val periodic = PeriodicWorkRequestBuilder<CocClanTrackingWorker>(6, TimeUnit.HOURS)
            .setConstraints(constraints)
            .setBackoffCriteria(BackoffPolicy.EXPONENTIAL, 1, TimeUnit.MINUTES)
            .build()
        manager.enqueueUniquePeriodicWork(PERIODIC_WORK, ExistingPeriodicWorkPolicy.KEEP, periodic)
    }

    fun cancel(context: Context) {
        val manager = WorkManager.getInstance(context.applicationContext)
        manager.cancelUniqueWork(ONE_TIME_WORK)
        manager.cancelUniqueWork(PERIODIC_WORK)
    }
}

internal class CocClanTrackingWorker(
    context: Context,
    params: WorkerParameters
) : CoroutineWorker(context, params) {
    override suspend fun doWork(): Result {
        val context = applicationContext
        if (CocCloudSessionStore.accessToken(context).isNullOrBlank()) return Result.success()
        val tracked = CocTrackedClanStore.list(context).take(10)
        if (tracked.isEmpty()) return Result.success()

        var shouldRetry = false
        for (clan in tracked) {
            try {
                val response = CocLookupApi.lookup(context, "clan", mapOf("tag" to clan.tag))
                val data = response.optJSONObject("data") ?: continue
                val changes = CocTrackedClanStore.changedFields(clan.snapshot, data)
                val mayUpdateSnapshot = if (changes.isNotEmpty()) {
                    val name = data.optString("name").ifBlank { clan.name }
                    val title = "Bang hội có thay đổi: $name"
                    val body = changes.take(4).joinToString("\n")
                    val eventId = "clan-change:${clan.tag}:${data.toString().hashCode()}"
                    CocLocalNotificationCenter.show(context, eventId, title, body)
                } else {
                    true
                }
                // Keep the previous baseline when Android blocks notifications so the alert can retry on a later run.
                if (mayUpdateSnapshot) CocTrackedClanStore.updateSnapshot(context, clan.tag, data)
            } catch (error: Exception) {
                val message = error.message.orEmpty()
                if (message.contains("401") || message.contains("403") ||
                    message.contains("hết hạn", ignoreCase = true) ||
                    message.contains("không hợp lệ", ignoreCase = true)
                ) return Result.success()
                if (message.contains("429") || message.contains("503") ||
                    message.contains("timeout", ignoreCase = true) ||
                    message.contains("kết nối", ignoreCase = true)
                ) shouldRetry = true
            }
        }
        return if (shouldRetry) Result.retry() else Result.success()
    }
}
