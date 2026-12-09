package com.coc.lio.data

import com.coc.lio.BuildConfig
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONArray
import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.net.HttpURLConnection
import java.net.URL
import java.util.concurrent.ConcurrentHashMap

/**
 * Read-only client for the public COC-LIO Clash of Clans ID archive.
 *
 * This client resolves IDs and returns provenance/availability metadata only.
 * It deliberately does not download or display APK-extracted game artwork.
 * COC-LIO's artwork layer must continue using its separately verified
 * Supercell-approved artwork catalogue and policy.
 */
internal object CocIdArchiveClient {
    private const val MAX_JSON_BYTES = 8 * 1024 * 1024
    private const val CONNECT_TIMEOUT_MS = 15_000
    private const val READ_TIMEOUT_MS = 25_000

    private val jsonCache = ConcurrentHashMap<String, JSONObject>()

    private val baseUrl: String
        get() = BuildConfig.COC_ID_ARCHIVE_BASE_URL.trimEnd('/')

    data class Reference(
        val field: String,
        val value: String?,
        val status: String,
        val matchMethod: String?,
        val exportName: String?,
        val containerReference: String?,
        val assetKeys: List<String>
    )

    data class Entity(
        val globalId: String,
        val name: String?,
        val textId: String?,
        val table: String?,
        val sourceFile: String?,
        val sourceRowIndex: Int?,
        val references: List<Reference>
    )

    data class Asset(
        val assetKey: String,
        val source: String?,
        val sourceTable: String?,
        val sourceRowIndex: Int?,
        val assetPath: String?,
        val assetFilename: String?,
        val assetType: String?,
        val shortId: String?,
        val uuid: String?,
        val assetDimension: String?,
        val category: String?,
        val presentInApk: Boolean,
        val storedInRepository: Boolean,
        val storagePath: String?,
        val sha256: String?,
        val extension: String?
    )

    data class Lookup(
        val gameDataVersion: String,
        val sourceApkBuildVersion: String?,
        val queryType: String,
        val queryValue: String,
        val entities: List<Entity>,
        val assets: List<Asset>,
        val matchedReferenceCount: Int,
        val unresolvedReferenceCount: Int
    )

    suspend fun lookupGlobalId(globalId: String): Lookup = withContext(Dispatchers.IO) {
        require(globalId.matches(Regex("[0-9]{1,20}"))) {
            "GlobalID không hợp lệ."
        }
        lookupIndexedValue("global_id", globalId)
    }

    /** ShortID is an asset-registry key, not a game GlobalID. */
    suspend fun lookupShortId(shortId: String): Lookup = withContext(Dispatchers.IO) {
        require(shortId.matches(Regex("[0-9]{1,12}"))) {
            "ShortID không hợp lệ."
        }
        lookupIndexedValue("short_id", shortId)
    }

    suspend fun lookupUuid(uuid: String): Lookup = withContext(Dispatchers.IO) {
        require(uuid.matches(Regex("(?i)[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"))) {
            "UUID không hợp lệ."
        }
        lookupIndexedValue("uuid", uuid)
    }

    suspend fun lookupAssetPath(assetPath: String): Lookup = withContext(Dispatchers.IO) {
        val normalized = normalizeAssetPath(assetPath)
        require(normalized.isNotBlank() && !normalized.split('/').contains("..")) {
            "Đường dẫn asset không hợp lệ."
        }
        lookupIndexedValue("path", normalized)
    }

    private suspend fun lookupIndexedValue(queryType: String, queryValue: String): Lookup {
        require(baseUrl.startsWith("https://")) {
            "Kho ID chưa được cấu hình HTTPS."
        }

        val latest = getJson("data/latest.json")
        val active = latest.optJSONObject("active_catalog")
            ?: throw IllegalStateException("Kho ID chưa có active catalog.")
        val version = active.optString("game_data_version")
            .takeIf { it.isNotBlank() }
            ?: throw IllegalStateException("Kho ID chưa công bố phiên bản dữ liệu.")
        val sourceBuild = active.optString("source_apk_build_version").takeIf { it.isNotBlank() }
        val versionRoot = "data/generated/$version"
        val manifest = getJson("$versionRoot/asset-map/manifest.json")
        val querySection = when (queryType) {
            "global_id" -> "by_global_id"
            "short_id" -> "by_short_id"
            "uuid" -> "by_uuid"
            "path" -> "by_path"
            else -> throw IllegalArgumentException("Loại ID không được hỗ trợ.")
        }
        val keyField = when (queryType) {
            "global_id" -> "global_id"
            "short_id" -> "short_id"
            "uuid" -> "uuid"
            else -> "path"
        }

        val indexItems = mutableListOf<JSONObject>()
        val chunkList = manifest.optJSONObject("chunks")?.optJSONArray(querySection)
            ?: JSONArray()
        for (i in 0 until chunkList.length()) {
            val chunk = chunkList.optJSONObject(i) ?: continue
            val chunkPath = safeRelativePath(chunk.optString("path"))
            val payload = getJson("$versionRoot/asset-map/$chunkPath")
            val records = payload.optJSONArray("items") ?: JSONArray()
            for (j in 0 until records.length()) {
                val item = records.optJSONObject(j) ?: continue
                val raw = item.optString(keyField).takeIf { it.isNotBlank() } ?: continue
                val matches = if (queryType == "path") {
                    normalizeAssetPath(raw).equals(normalizeAssetPath(queryValue), ignoreCase = true)
                } else {
                    raw.equals(queryValue, ignoreCase = true)
                }
                if (matches) indexItems += item
            }
        }

        val entities = mutableListOf<Entity>()
        val references = mutableListOf<Reference>()
        val assetKeys = linkedSetOf<String>()

        if (queryType == "global_id") {
            for (item in indexItems) {
                val entityRows = item.optJSONArray("entities") ?: JSONArray()
                for (rowIndex in 0 until entityRows.length()) {
                    val row = entityRows.optJSONObject(rowIndex) ?: continue
                    val entityId = row.optString("global_id").ifBlank { queryValue }
                    val rowReferences = mutableListOf<Reference>()
                    val refArray = row.optJSONArray("asset_references") ?: JSONArray()
                    for (refIndex in 0 until refArray.length()) {
                        val ref = refArray.optJSONObject(refIndex) ?: continue
                        val keys = ref.optJSONArray("asset_keys").toStringList()
                        val status = ref.optString("status", "unresolved")
                        val reference = Reference(
                            field = ref.optString("field"),
                            value = ref.optString("value").takeIf { it.isNotBlank() },
                            status = status,
                            matchMethod = ref.optString("match_method").takeIf { it.isNotBlank() },
                            exportName = ref.optString("export_name").takeIf { it.isNotBlank() },
                            containerReference = ref.optString("container_reference").takeIf { it.isNotBlank() },
                            assetKeys = keys
                        )
                        rowReferences += reference
                        references += reference
                        if (status == "matched") assetKeys += keys
                    }
                    entities += Entity(
                        globalId = entityId,
                        name = row.optString("name").takeIf { it.isNotBlank() },
                        textId = row.optString("text_id").takeIf { it.isNotBlank() },
                        table = row.optString("table").takeIf { it.isNotBlank() },
                        sourceFile = row.optString("source_file").takeIf { it.isNotBlank() },
                        sourceRowIndex = row.optIntOrNull("source_row_index"),
                        references = rowReferences
                    )
                }
            }
        } else {
            for (item in indexItems) {
                assetKeys += item.optJSONArray("asset_keys").toStringList()
            }
        }

        val assets = resolveAssetKeys(versionRoot, manifest, assetKeys)
        return Lookup(
            gameDataVersion = version,
            sourceApkBuildVersion = sourceBuild,
            queryType = queryType,
            queryValue = queryValue,
            entities = entities,
            assets = assets,
            matchedReferenceCount = references.count { it.status == "matched" },
            unresolvedReferenceCount = references.count { it.status != "matched" }
        )
    }

    private suspend fun resolveAssetKeys(
        versionRoot: String,
        manifest: JSONObject,
        assetKeys: Set<String>
    ): List<Asset> {
        if (assetKeys.isEmpty()) return emptyList()

        val keyIndexPath = manifest.optString("asset_key_index_path")
            .takeIf { it.isNotBlank() }
        val keysByChunk = linkedMapOf<String, MutableList<Pair<String, Int>>>()

        if (keyIndexPath != null) {
            val keyIndexPathSafe = safeRelativePath(keyIndexPath)
            val keyIndex = getJson("$versionRoot/asset-map/$keyIndexPathSafe")
            val records = keyIndex.optJSONObject("items") ?: JSONObject()
            for (key in assetKeys) {
                val locator = records.optJSONObject(key) ?: continue
                val chunk = safeRelativePath(locator.optString("chunk_path"))
                val index = locator.optInt("record_index", -1)
                if (index >= 0) keysByChunk.getOrPut(chunk) { mutableListOf() }.add(key to index)
            }
        }

        // Support older catalog versions without the compact asset-key index.
        if (keyIndexPath == null) {
            val chunkList = manifest.optJSONObject("chunks")?.optJSONArray("assets") ?: JSONArray()
            for (i in 0 until chunkList.length()) {
                val chunk = chunkList.optJSONObject(i) ?: continue
                val chunkPath = safeRelativePath(chunk.optString("path"))
                keysByChunk[chunkPath] = assetKeys.map { it to -1 }.toMutableList()
            }
        }

        val found = linkedMapOf<String, Asset>()
        for ((chunkPath, wanted) in keysByChunk) {
            val payload = getJson("$versionRoot/asset-map/$chunkPath")
            val records = payload.optJSONArray("assets") ?: JSONArray()
            val wantedKeys = wanted.map { it.first }.toSet()
            for (i in 0 until records.length()) {
                val item = records.optJSONObject(i) ?: continue
                val key = item.optString("asset_key")
                if (key in wantedKeys) found[key] = item.toAsset()
            }
            for ((key, recordIndex) in wanted) {
                if (recordIndex in 0 until records.length()) {
                    val item = records.optJSONObject(recordIndex) ?: continue
                    if (item.optString("asset_key") == key) found[key] = item.toAsset()
                }
            }
        }
        return assetKeys.mapNotNull { found[it] }
    }

    private suspend fun getJson(relativePath: String): JSONObject {
        val safePath = safeRelativePath(relativePath)
        val cacheKey = "$baseUrl/$safePath"
        jsonCache[cacheKey]?.let { return it }
        val body = download(cacheKey)
        val parsed = try {
            JSONObject(body)
        } catch (error: Exception) {
            throw IllegalStateException("Dữ liệu kho ID không đúng định dạng JSON: $safePath", error)
        }
        jsonCache.putIfAbsent(cacheKey, parsed)
        return jsonCache[cacheKey] ?: parsed
    }

    private fun download(url: String): String {
        val connection = (URL(url).openConnection() as HttpURLConnection).apply {
            requestMethod = "GET"
            instanceFollowRedirects = false
            connectTimeout = CONNECT_TIMEOUT_MS
            readTimeout = READ_TIMEOUT_MS
            setRequestProperty("Accept", "application/json")
            setRequestProperty("User-Agent", "COC-LIO-Android/" + BuildConfig.VERSION_NAME)
        }
        try {
            val code = connection.responseCode
            if (code !in 200..299) {
                throw IllegalStateException("Không tải được dữ liệu kho ID (HTTP $code).")
            }
            val contentLength = connection.contentLengthLong
            if (contentLength > MAX_JSON_BYTES) {
                throw IllegalStateException("Tệp chỉ mục kho ID vượt giới hạn kích thước.")
            }
            val output = ByteArrayOutputStream()
            connection.inputStream.use { input ->
                val buffer = ByteArray(16 * 1024)
                var total = 0
                while (true) {
                    val count = input.read(buffer)
                    if (count < 0) break
                    total += count
                    if (total > MAX_JSON_BYTES) {
                        throw IllegalStateException("Tệp chỉ mục kho ID vượt giới hạn kích thước.")
                    }
                    output.write(buffer, 0, count)
                }
            }
            return output.toString(Charsets.UTF_8.name())
        } finally {
            connection.disconnect()
        }
    }

    private fun JSONObject.toAsset(): Asset {
        val assetFilename = optString("asset_filename").takeIf { it.isNotBlank() && it != "null" }
        val storagePath = optString("storage_path").takeIf { it.isNotBlank() && it != "null" }
        val extensionSource = assetFilename ?: storagePath.orEmpty()
        val extension = extensionSource.substringAfterLast('.', "")
            .takeIf { it.isNotBlank() }
            ?.let { ".$it".lowercase() }
        return Asset(
            assetKey = optString("asset_key"),
            source = optString("source").takeIf { it.isNotBlank() && it != "null" },
            sourceTable = optString("source_table").takeIf { it.isNotBlank() && it != "null" },
            sourceRowIndex = optIntOrNull("source_row_index"),
            assetPath = optString("asset_path").takeIf { it.isNotBlank() && it != "null" },
            assetFilename = assetFilename,
            assetType = optString("asset_type").takeIf { it.isNotBlank() && it != "null" },
            shortId = optString("short_id").takeIf { it.isNotBlank() && it != "null" },
            uuid = optString("uuid").takeIf { it.isNotBlank() && it != "null" },
            assetDimension = optString("asset_dimension").takeIf { it.isNotBlank() && it != "null" },
            category = optString("category").takeIf { it.isNotBlank() && it != "null" }
                ?: optString("apk_inventory_category").takeIf { it.isNotBlank() && it != "null" },
            presentInApk = optBoolean("present_in_apk", false),
            storedInRepository = optBoolean("stored_in_repository", false),
            storagePath = storagePath,
            sha256 = optString("sha256").takeIf { it.isNotBlank() && it != "null" },
            extension = extension
        )
    }

    private fun JSONObject.optIntOrNull(name: String): Int? =
        if (isNull(name) || !has(name)) null else optInt(name)

    private fun JSONArray?.toStringList(): List<String> {
        if (this == null) return emptyList()
        return buildList {
            for (index in 0 until length()) {
                val value = optString(index)
                if (value.isNotBlank() && value != "null") add(value)
            }
        }
    }

    private fun safeRelativePath(value: String): String {
        val normalized = value.trim().replace('\\', '/')
        require(
            normalized.isNotBlank() &&
                !normalized.startsWith("/") &&
                !normalized.split('/').contains("..")
        ) { "Đường dẫn catalog không hợp lệ." }
        return normalized
    }

    private fun normalizeAssetPath(value: String): String {
        var path = value.trim().replace('\\', '/').removePrefix("/")
        if (path.startsWith("assets/", ignoreCase = true)) path = path.substring(7)
        while (path.contains("//")) path = path.replace("//", "/")
        return path
    }
}
