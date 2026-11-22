package com.huyhoa.coclio.data

import android.content.Context
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.util.Base64
import org.json.JSONArray
import org.json.JSONObject
import java.util.UUID
import java.security.KeyStore
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

data class DeletedVillageRecord(
    val id: String,
    val tag: String,
    val villageName: String?,
    val deletedAt: Long,
    val snapshots: List<VillageSnapshot>,
    val wasPinned: Boolean
)

object VillageStore {
    private const val PREFS = "coc_lio_local"
    private const val KEY_HISTORY = "village_snapshots"
    private const val MAX_SNAPSHOTS = 50
    private const val MAX_DELETED_RECORDS = 20
    private const val ANDROID_KEY_STORE = "AndroidKeyStore"
    private const val KEY_ALIAS = "coc_lio_village_data_aes256_gcm_v1"
    private const val ENCRYPTED_PREFIX = "enc:v1:"
    private const val GCM_IV_BYTES = 12
    private const val GCM_TAG_BITS = 128
    private const val GCM_TAG_BYTES = GCM_TAG_BITS / 8

    private fun historyKey(profile: String): String =
        if (profile == "local") KEY_HISTORY
        else KEY_HISTORY + "_" + profile.hashCode().toUInt().toString(16)

    private fun namesKey(profile: String): String =
        "village_names_" + profile.hashCode().toUInt().toString(16)

    private fun pinsKey(profile: String): String =
        "village_pins_" + profile.hashCode().toUInt().toString(16)

    private fun deletedKey(profile: String): String =
        "village_deleted_" + profile.hashCode().toUInt().toString(16)

    private fun preferences(context: Context) =
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)

    private fun readStoredString(context: Context, key: String, defaultValue: String): String {
        val stored = preferences(context).getString(key, null) ?: return defaultValue
        if (stored.startsWith(ENCRYPTED_PREFIX)) {
            return decryptStoredValue(key, stored.removePrefix(ENCRYPTED_PREFIX))
        }
        writeStoredString(context, key, stored)
        return stored
    }

    private fun writeStoredString(context: Context, key: String, value: String) {
        val cipher = Cipher.getInstance("AES/GCM/NoPadding")
        cipher.init(Cipher.ENCRYPT_MODE, encryptionKey())
        cipher.updateAAD(associatedData(key))
        val encrypted = cipher.doFinal(value.toByteArray(Charsets.UTF_8))
        preferences(context).edit()
            .putString(key, ENCRYPTED_PREFIX + Base64.encodeToString(cipher.iv + encrypted, Base64.NO_WRAP))
            .apply()
    }

    private fun decryptStoredValue(key: String, encoded: String): String {
        val payload = Base64.decode(encoded, Base64.NO_WRAP)
        require(payload.size > GCM_IV_BYTES + GCM_TAG_BYTES) { "Dữ liệu COC-LIO không hợp lệ." }
        val iv = payload.copyOfRange(0, GCM_IV_BYTES)
        val encrypted = payload.copyOfRange(GCM_IV_BYTES, payload.size)
        val cipher = Cipher.getInstance("AES/GCM/NoPadding")
        cipher.init(Cipher.DECRYPT_MODE, encryptionKey(), GCMParameterSpec(GCM_TAG_BITS, iv))
        cipher.updateAAD(associatedData(key))
        return String(cipher.doFinal(encrypted), Charsets.UTF_8)
    }

    private fun associatedData(key: String): ByteArray =
        "COC-LIO|VillageStore|$key|v1".toByteArray(Charsets.UTF_8)

    private fun encryptionKey(): SecretKey {
        val store = KeyStore.getInstance(ANDROID_KEY_STORE).apply { load(null) }
        (store.getKey(KEY_ALIAS, null) as? SecretKey)?.let { return it }
        val generator = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, ANDROID_KEY_STORE)
        generator.init(
            KeyGenParameterSpec.Builder(
                KEY_ALIAS,
                KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT
            )
                .setKeySize(256)
                .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
                .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
                .setRandomizedEncryptionRequired(true)
                .build()
        )
        return generator.generateKey()
    }

    private fun readNames(context: Context, profile: String): JSONObject {
        val raw = readStoredString(context, namesKey(profile), "{}")
        return runCatching { JSONObject(raw) }.getOrElse { JSONObject() }
    }

    fun pinnedTags(context: Context, profile: String = "local"): List<String> {
        val raw = readStoredString(context, pinsKey(profile), "[]")
        val array = runCatching { JSONArray(raw) }.getOrElse { JSONArray() }
        return (0 until array.length()).mapNotNull {
            array.optString(it).takeIf(String::isNotBlank)
        }
    }

    fun setPinned(context: Context, tag: String, pinned: Boolean, profile: String = "local") {
        val tags = pinnedTags(context, profile).toMutableList()
        if (pinned) {
            tags.remove(tag)
            tags.add(tag)
        } else {
            tags.removeAll { it == tag }
        }
        val array = JSONArray()
        tags.forEach(array::put)
        writeStoredString(context, pinsKey(profile), array.toString())
    }

    fun loadAll(context: Context, profile: String = "local"): List<VillageSnapshot> {
        enforceSnapshotLimit(context, profile)
        val prefs = preferences(context)
        val rawHistory = readStoredString(context, historyKey(profile), "[]")
        val array = runCatching { JSONArray(rawHistory) }.getOrElse { JSONArray() }
        val names = readNames(context, profile)
        val snapshots = mutableListOf<VillageSnapshot>()

        for (index in 0 until array.length()) {
            val entry = array.optJSONObject(index) ?: continue
            val raw = entry.optString("raw", "")
            if (raw.isBlank()) continue
            runCatching { VillageParser.parse(raw) }.getOrNull()?.let { parsed ->
                val savedName = names.optString(parsed.tag, "").trim()
                snapshots += parsed.copy(
                    villageName = savedName.takeIf { it.isNotBlank() } ?: parsed.villageName
                )
            }
        }

        val pinOrder = pinnedTags(context, profile).withIndex().associate { it.value to it.index }
        return snapshots.sortedWith(
            compareBy<VillageSnapshot> { pinOrder[it.tag] ?: Int.MAX_VALUE }
                .thenByDescending { it.timestamp }
        )
    }

    private fun enforceSnapshotLimit(context: Context, profile: String) {
        val prefs = preferences(context)
        val historyKey = historyKey(profile)
        val deletedKey = deletedKey(profile)
        val history = runCatching {
            JSONArray(readStoredString(context, historyKey, "[]"))
        }.getOrElse { JSONArray() }
        val deleted = runCatching {
            JSONArray(readStoredString(context, deletedKey, "[]"))
        }.getOrElse { JSONArray() }

        val timestamps = linkedMapOf<String, Long>()
        for (index in 0 until history.length()) {
            val entry = history.optJSONObject(index) ?: continue
            val tag = entry.optString("tag", "")
            val timestamp = entry.optLong("timestamp", 0L)
            if (tag.isNotBlank() && timestamp > 0L) {
                timestamps["$tag|$timestamp"] = timestamp
            }
        }
        for (index in 0 until deleted.length()) {
            val record = deleted.optJSONObject(index) ?: continue
            val tag = record.optString("tag", "")
            val snapshots = record.optJSONArray("snapshots") ?: JSONArray()
            for (snapshotIndex in 0 until snapshots.length()) {
                val snapshot = snapshots.optJSONObject(snapshotIndex) ?: continue
                val timestamp = snapshot.optLong("timestamp", 0L)
                if (tag.isNotBlank() && timestamp > 0L) {
                    timestamps["$tag|$timestamp"] = timestamp
                }
            }
        }

        val keep = timestamps.entries
            .sortedByDescending { it.value }
            .take(MAX_SNAPSHOTS)
            .map { it.key }
            .toSet()

        val keptHistory = JSONArray()
        val seen = mutableSetOf<String>()
        for (index in 0 until history.length()) {
            val entry = history.optJSONObject(index) ?: continue
            val tag = entry.optString("tag", "")
            val timestamp = entry.optLong("timestamp", 0L)
            val key = "$tag|$timestamp"
            if (key in keep && seen.add(key)) keptHistory.put(entry)
        }

        val keptDeleted = JSONArray()
        for (index in 0 until deleted.length()) {
            val record = deleted.optJSONObject(index) ?: continue
            val tag = record.optString("tag", "")
            val snapshots = record.optJSONArray("snapshots") ?: JSONArray()
            val keptSnapshots = JSONArray()
            for (snapshotIndex in 0 until snapshots.length()) {
                val snapshot = snapshots.optJSONObject(snapshotIndex) ?: continue
                val timestamp = snapshot.optLong("timestamp", 0L)
                val key = "$tag|$timestamp"
                if (key in keep && seen.add(key)) keptSnapshots.put(snapshot)
            }
            val copiedRecord = runCatching { JSONObject(record.toString()) }
                .getOrElse { JSONObject() }
            copiedRecord.put("snapshots", keptSnapshots)
            keptDeleted.put(copiedRecord)
        }

        writeStoredString(context, historyKey, keptHistory.toString())
        writeStoredString(context, deletedKey, keptDeleted.toString())
    }

    fun storedSnapshotCount(context: Context, profile: String = "local"): Int {
        enforceSnapshotLimit(context, profile)
        val prefs = preferences(context)
        val history = runCatching {
            JSONArray(readStoredString(context, historyKey(profile), "[]"))
        }.getOrElse { JSONArray() }
        val deleted = runCatching {
            JSONArray(readStoredString(context, deletedKey(profile), "[]"))
        }.getOrElse { JSONArray() }
        val keys = mutableSetOf<String>()
        for (index in 0 until history.length()) {
            val entry = history.optJSONObject(index) ?: continue
            val tag = entry.optString("tag", "")
            val timestamp = entry.optLong("timestamp", 0L)
            if (tag.isNotBlank() && timestamp > 0L) keys.add("$tag|$timestamp")
        }
        for (index in 0 until deleted.length()) {
            val record = deleted.optJSONObject(index) ?: continue
            val tag = record.optString("tag", "")
            val snapshots = record.optJSONArray("snapshots") ?: JSONArray()
            for (snapshotIndex in 0 until snapshots.length()) {
                val timestamp = snapshots.optJSONObject(snapshotIndex)?.optLong("timestamp", 0L) ?: 0L
                if (tag.isNotBlank() && timestamp > 0L) keys.add("$tag|$timestamp")
            }
        }
        return keys.size.coerceAtMost(MAX_SNAPSHOTS)
    }

    private fun writeHistory(context: Context, snapshots: List<VillageSnapshot>, profile: String) {
        val array = JSONArray()
        snapshots.distinctBy { it.tag to it.timestamp }
            .sortedByDescending { it.timestamp }
            .take(MAX_SNAPSHOTS)
            .forEach { item ->
            array.put(
                JSONObject()
                    .put("tag", item.tag)
                    .put("timestamp", item.timestamp)
                    .put("raw", item.rawJson)
            )
        }
        writeStoredString(context, historyKey(profile), array.toString())
    }

    fun save(
        context: Context,
        snapshot: VillageSnapshot,
        profile: String = "local",
        villageNameOverride: String? = null
    ): Boolean {
        val alreadyStored = loadAll(context, profile).any {
            it.tag == snapshot.tag && it.timestamp == snapshot.timestamp
        }
        if (!alreadyStored && storedSnapshotCount(context, profile) >= MAX_SNAPSHOTS) {
            return false
        }

        val prefs = preferences(context)
        val nameOverride = villageNameOverride?.trim().orEmpty()
        if (nameOverride.isNotBlank()) {
            val names = readNames(context, profile)
            names.put(snapshot.tag, nameOverride)
            writeStoredString(context, namesKey(profile), names.toString())
        }

        val existing = loadAll(context, profile)
            .filterNot { it.tag == snapshot.tag && it.timestamp == snapshot.timestamp }
        writeHistory(context, listOf(snapshot) + existing, profile)
        enforceSnapshotLimit(context, profile)
        return true
    }

    fun deleteVillage(context: Context, tag: String, profile: String = "local"): Boolean {
        val all = loadAll(context, profile)
        val removed = all.filter { it.tag == tag }
        if (removed.isEmpty()) return false

        val wasPinned = pinnedTags(context, profile).contains(tag)
        val names = readNames(context, profile)
        val savedName = names.optString(tag, "").trim()
            .takeIf { it.isNotBlank() } ?: removed.firstOrNull()?.villageName
        val snapshots = JSONArray()
        removed.forEach { snapshot ->
            snapshots.put(JSONObject().put("timestamp", snapshot.timestamp).put("raw", snapshot.rawJson))
        }

        val raw = readStoredString(context, deletedKey(profile), "[]")
        val stored = runCatching { JSONArray(raw) }.getOrElse { JSONArray() }
        val updated = JSONArray()
        for (index in 0 until stored.length()) updated.put(stored.get(index))
        val deletedAt = System.currentTimeMillis() / 1000L
        updated.put(
            JSONObject()
                .put("id", UUID.randomUUID().toString())
                .put("tag", tag)
                .put("name", savedName ?: "")
                .put("deleted_at", deletedAt)
                .put("was_pinned", wasPinned)
                .put("snapshots", snapshots)
        )

        val trimmed = JSONArray()
        val start = (updated.length() - MAX_DELETED_RECORDS).coerceAtLeast(0)
        for (index in start until updated.length()) trimmed.put(updated.get(index))
        writeStoredString(context, deletedKey(profile), trimmed.toString())

        writeHistory(context, all.filterNot { it.tag == tag }, profile)
        if (wasPinned) setPinned(context, tag, false, profile)
        enforceSnapshotLimit(context, profile)
        return true
    }

    fun loadDeleted(context: Context, profile: String = "local"): List<DeletedVillageRecord> {
        enforceSnapshotLimit(context, profile)
        val raw = readStoredString(context, deletedKey(profile), "[]")
        val array = runCatching { JSONArray(raw) }.getOrElse { JSONArray() }
        val names = readNames(context, profile)
        val result = mutableListOf<DeletedVillageRecord>()

        for (index in 0 until array.length()) {
            val entry = array.optJSONObject(index) ?: continue
            val tag = entry.optString("tag", "")
            if (tag.isBlank()) continue
            val snapshotsArray = entry.optJSONArray("snapshots") ?: JSONArray()
            val snapshots = mutableListOf<VillageSnapshot>()
            for (snapshotIndex in 0 until snapshotsArray.length()) {
                val rawSnapshot = snapshotsArray.optJSONObject(snapshotIndex)?.optString("raw", "").orEmpty()
                if (rawSnapshot.isBlank()) continue
                runCatching { VillageParser.parse(rawSnapshot) }.getOrNull()?.let { parsed ->
                    val entryName = entry.optString("name", "").trim()
                    val savedName = names.optString(tag, "").trim()
                    snapshots += parsed.copy(
                        villageName = entryName.takeIf { it.isNotBlank() }
                            ?: savedName.takeIf { it.isNotBlank() }
                            ?: parsed.villageName
                    )
                }
            }
            val deletedAt = entry.optLong("deleted_at", 0L)
            result += DeletedVillageRecord(
                id = entry.optString("id", "").takeIf { it.isNotBlank() } ?: "$tag:$deletedAt:$index",
                tag = tag,
                villageName = entry.optString("name", "").trim().takeIf { it.isNotBlank() }
                    ?: snapshots.firstOrNull()?.villageName,
                deletedAt = deletedAt,
                snapshots = snapshots.sortedByDescending { it.timestamp },
                wasPinned = entry.optBoolean("was_pinned", false)
            )
        }
        return result.sortedByDescending { it.deletedAt }
    }

    fun permanentlyDelete(context: Context, recordId: String, profile: String = "local"): Boolean {
        val raw = readStoredString(context, deletedKey(profile), "[]")
        val array = runCatching { JSONArray(raw) }.getOrElse { JSONArray() }
        val updated = JSONArray()
        var removed = false
        for (index in 0 until array.length()) {
            val entry = array.optJSONObject(index) ?: continue
            val id = entry.optString("id", "").takeIf { it.isNotBlank() }
                ?: entry.optString("tag", "") + ":" + entry.optLong("deleted_at", 0L) + ":" + index
            if (id == recordId) removed = true else updated.put(entry)
        }
        if (removed) writeStoredString(context, deletedKey(profile), updated.toString())
        return removed
    }

    fun restoreDeleted(
        context: Context,
        recordId: String,
        profile: String = "local"
    ): Boolean {
        val record = loadDeleted(context, profile).firstOrNull { it.id == recordId } ?: return false
        if (record.snapshots.isEmpty()) return false

        val existing = loadAll(context, profile)
        writeHistory(context, existing + record.snapshots, profile)
        if (record.wasPinned) setPinned(context, record.tag, true, profile)

        val raw = readStoredString(context, deletedKey(profile), "[]")
        val array = runCatching { JSONArray(raw) }.getOrElse { JSONArray() }
        val updated = JSONArray()
        for (index in 0 until array.length()) {
            val entry = array.optJSONObject(index) ?: continue
            val id = entry.optString("id", "").takeIf { it.isNotBlank() }
                ?: entry.optString("tag", "") + ":" + entry.optLong("deleted_at", 0L) + ":" + index
            if (id != recordId) updated.put(entry)
        }
        writeStoredString(context, deletedKey(profile), updated.toString())
        enforceSnapshotLimit(context, profile)
        return true
    }
}
