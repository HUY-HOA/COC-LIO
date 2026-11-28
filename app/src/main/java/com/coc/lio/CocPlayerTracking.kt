package com.coc.lio

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject

internal data class CocTrackedPlayer(
    val tag: String,
    val name: String,
    val snapshot: JSONObject,
    val lastCheckedAt: Long
)

internal object CocTrackedPlayerStore {
    private const val PREFS = "coc_lio_player_tracking"
    private const val LIMIT = 10

    private fun storageKey(context: Context): String {
        val identity = CocCloudSessionStore.cachedUserId(context)
            ?: CocCloudSessionStore.cachedEmail(context)
            ?: "no-account"
        val safe = identity.trim().replace(Regex("[^A-Za-z0-9_-]"), "_").take(90)
        return "tracked_" + safe.ifBlank { "no-account" }
    }

    fun list(context: Context): List<CocTrackedPlayer> {
        val raw = context.applicationContext.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            .getString(storageKey(context), null) ?: return emptyList()
        return runCatching {
            val array = JSONArray(raw)
            buildList {
                for (index in 0 until array.length()) {
                    val item = array.optJSONObject(index) ?: continue
                    val tag = item.optString("tag").trim().uppercase()
                    if (tag.isBlank()) continue
                    add(
                        CocTrackedPlayer(
                            tag = tag,
                            name = item.optString("name").ifBlank { tag },
                            snapshot = item.optJSONObject("snapshot") ?: JSONObject(),
                            lastCheckedAt = item.optLong("lastCheckedAt", 0L)
                        )
                    )
                }
            }.take(LIMIT)
        }.getOrDefault(emptyList())
    }

    private fun write(context: Context, items: List<CocTrackedPlayer>) {
        val array = JSONArray()
        items.take(LIMIT).forEach { item ->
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
    }

    fun add(context: Context, tag: String, name: String, snapshot: JSONObject): Boolean {
        val normalized = tag.trim().removePrefix("#").uppercase()
        if (!normalized.matches(Regex("[0289PYLQGRJCUV]{3,15}"))) return false
        val existing = list(context).toMutableList()
        val index = existing.indexOfFirst { it.tag == normalized }
        val item = CocTrackedPlayer(
            tag = normalized,
            name = name.ifBlank { normalized },
            snapshot = JSONObject(snapshot.toString()),
            lastCheckedAt = System.currentTimeMillis()
        )
        if (index >= 0) existing[index] = item
        else {
            if (existing.size >= LIMIT) return false
            existing.add(0, item)
        }
        write(context, existing)
        return true
    }

    fun remove(context: Context, tag: String) {
        write(context, list(context).filterNot { it.tag.equals(tag, ignoreCase = true) })
    }
}
