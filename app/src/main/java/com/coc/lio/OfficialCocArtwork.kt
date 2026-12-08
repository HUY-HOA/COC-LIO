package com.coc.lio

import android.content.Context
import androidx.compose.foundation.layout.Box
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.sp
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import coil.ImageLoader
import coil.compose.AsyncImage
import coil.disk.DiskCache
import coil.request.CachePolicy
import coil.request.ImageRequest
import com.coc.lio.data.CocUpgradeCatalog
import com.coc.lio.data.VillageItem
import java.io.File
import org.json.JSONArray
import org.json.JSONObject

internal data class OfficialArtworkResolution(
    val dataId: Int,
    val requestedLevel: Int?,
    val resolvedLevel: Int?,
    val assetType: String?,
    val verificationStatus: String,
    val assetPath: String? = null,
    val sha256: String? = null,
    val sourceProvider: String? = null,
    val sourceType: String? = null,
    val title: String? = null
) {
    val isVerified: Boolean
        get() = verificationStatus == "VERIFIED" &&
            assetPath?.matches(Regex("""^images/[0-9a-f]{64}\.webp$""")) == true &&
            sha256?.matches(Regex("[0-9a-f]{64}")) == true
}

/**
 * Resolves exact item/Base/category/role/level mappings from the bundled pack.
 * No neighbouring-level or cross-village fallback is permitted.
 */
internal object OfficialCocArtwork {
    private const val MANIFEST_FILE = "coc_artwork_bundle.json"
    private val entityIconCategories = setOf(
        "troop", "siege-machine", "squad", "spell", "hero",
        "pet", "hero-equipment", "guardian"
    )

    @Volatile
    private var cachedManifest: JSONObject? = null

    @Volatile
    private var cachedImageLoader: ImageLoader? = null

    fun imageLoader(context: Context): ImageLoader {
        cachedImageLoader?.let { return it }
        return synchronized(this) {
            cachedImageLoader ?: ImageLoader.Builder(context.applicationContext)
                .diskCache {
                    DiskCache.Builder()
                        .directory(File(context.cacheDir, "coc-artwork-coil"))
                        .maxSizeBytes(96L * 1024L * 1024L)
                        .build()
                }
                .build()
                .also { cachedImageLoader = it }
        }
    }

    private fun manifest(context: Context): JSONObject? {
        cachedManifest?.let { return it }
        return synchronized(this) {
            cachedManifest ?: runCatching {
                context.assets.open(MANIFEST_FILE).bufferedReader().use { reader ->
                    JSONObject(reader.readText())
                }.also { parsed ->
                    require(parsed.optInt("schema_version") == 1)
                    require(parsed.optString("bundle_file") == "coc_artwork_bundle.zip")
                    cachedManifest = parsed
                }
            }.getOrNull()
        }
    }

    private fun titleBase(title: String): String? {
        val hasHome = Regex("(?i)(?:^|[^A-Za-z0-9])HV(?:[^A-Za-z0-9]|$)").containsMatchIn(title)
        val hasBuilder = Regex("(?i)(?:^|[^A-Za-z0-9])BB(?:[^A-Za-z0-9]|$)").containsMatchIn(title)
        return when {
            hasHome && hasBuilder -> "MIXED"
            hasHome -> "home"
            hasBuilder -> "builder"
            else -> null
        }
    }

    private fun validSource(provider: String, type: String): Boolean = when (provider) {
        "Supercell" -> type in setOf(
            "official_fankit", "official_supercell_support", "official_supercell_blog"
        )
        "ClashKing" -> type == "clashking_assets"
        "chiefpansancolt/clash-of-clans-data" -> type == "legacy_clash_data"
        else -> false
    }

    internal fun resolveFromManifest(
        manifest: JSONObject?,
        dataId: Int,
        expectedBase: String,
        expectedCategory: String,
        requestedLevel: Int?
    ): OfficialArtworkResolution {
        if (manifest?.optInt("schema_version") != 1) {
            return OfficialArtworkResolution(dataId, requestedLevel, null, null, "INVALID_MANIFEST")
        }
        val itemRecord = manifest.optJSONObject("catalog")?.optJSONObject(dataId.toString())
            ?: return OfficialArtworkResolution(dataId, requestedLevel, null, null, "NOT_AVAILABLE")

        val normalizedBase = expectedBase.trim().lowercase()
        val normalizedCategory = expectedCategory.trim().lowercase()
        val manifestBase = itemRecord.optString("base").trim().lowercase()
        val manifestCategory = itemRecord.optString("category").trim().lowercase()
        if (normalizedBase !in setOf("home", "builder") ||
            manifestBase != normalizedBase ||
            manifestCategory.isBlank() ||
            manifestCategory != normalizedCategory
        ) {
            return OfficialArtworkResolution(dataId, requestedLevel, null, null, "INVALID_MAPPING")
        }

        if (itemRecord.optString("availability") != "AVAILABLE") {
            return OfficialArtworkResolution(dataId, requestedLevel, null, null, "NOT_AVAILABLE")
        }

        val images: JSONArray = itemRecord.optJSONArray("images")
            ?: return OfficialArtworkResolution(dataId, requestedLevel, null, null, "NOT_AVAILABLE")

        val selected = (0 until images.length())
            .asSequence()
            .mapNotNull { images.optJSONObject(it) }
            .firstOrNull { image ->
                val hasLevel = !image.isNull("level") && image.has("level")
                val roleMatches = if (requestedLevel == null) {
                    !hasLevel && image.optString("assetType") == "ENTITY_ICON"
                } else {
                    val exactLevel = hasLevel &&
                        image.optInt("level", -1) == requestedLevel &&
                        image.optString("assetType") == "LEVEL_ARTWORK"
                    val validGenericIcon = normalizedCategory in entityIconCategories &&
                        !hasLevel && image.optString("assetType") == "ENTITY_ICON"
                    exactLevel || validGenericIcon
                }
                roleMatches &&
                    image.optInt("dataId", -1) == dataId &&
                    image.optString("base").trim().lowercase() == normalizedBase &&
                    image.optString("category").trim().lowercase() == normalizedCategory &&
                    image.optString("verificationStatus") == "VERIFIED"
            }
            ?: return OfficialArtworkResolution(
                dataId = dataId,
                requestedLevel = requestedLevel,
                resolvedLevel = null,
                assetType = null,
                verificationStatus = if (requestedLevel == null) "NO_ENTITY_ICON" else "MISSING_LEVEL_ARTWORK"
            )

        val assetPath = selected.optString("assetPath").takeIf {
            it.matches(Regex("""^images/[0-9a-f]{64}\.webp$"""))
        }
        val checksum = selected.optString("sha256").takeIf {
            it.matches(Regex("[0-9a-f]{64}"))
        }
        val sourceProvider = selected.optString("sourceProvider")
        val sourceType = selected.optString("sourceType")
        val title = selected.optString("title").takeIf { it.isNotBlank() }

        if (sourceProvider == "Supercell" && title != null && titleBase(title) != normalizedBase) {
            return OfficialArtworkResolution(
                dataId, requestedLevel, null, selected.optString("assetType"),
                "INVALID_MAPPING", sourceProvider = sourceProvider, sourceType = sourceType, title = title
            )
        }

        if (assetPath == null || checksum == null ||
            assetPath.substringAfterLast('/').removeSuffix(".webp") != checksum ||
            !validSource(sourceProvider, sourceType)
        ) {
            return OfficialArtworkResolution(
                dataId, requestedLevel, null, selected.optString("assetType"),
                "INVALID_SOURCE", sourceProvider = sourceProvider, sourceType = sourceType, title = title
            )
        }

        return OfficialArtworkResolution(
            dataId = dataId,
            requestedLevel = requestedLevel,
            resolvedLevel = if (selected.isNull("level")) null else selected.optInt("level"),
            assetType = selected.optString("assetType"),
            verificationStatus = "VERIFIED",
            assetPath = assetPath,
            sha256 = checksum,
            sourceProvider = sourceProvider,
            sourceType = sourceType,
            title = title
        )
    }

    fun resolve(context: Context, item: VillageItem): OfficialArtworkResolution {
        val catalogEntry = CocUpgradeCatalog.all(context)[item.dataId]
            ?: return OfficialArtworkResolution(item.dataId, item.level, null, null, "INVALID_MAPPING")

        if (catalogEntry.base != item.base) {
            return OfficialArtworkResolution(item.dataId, item.level, null, null, "INVALID_MAPPING")
        }

        return resolveFromManifest(
            manifest = manifest(context),
            dataId = item.dataId,
            expectedBase = catalogEntry.base,
            expectedCategory = catalogEntry.category,
            requestedLevel = item.level
        )
    }

    fun resourceAsset(context: Context, resourceKey: String): Pair<String, String>? {
        val resource = manifest(context)?.optJSONObject("resources")?.optJSONObject(resourceKey) ?: return null
        if (resource.optString("verificationStatus") != "VERIFIED" ||
            resource.optString("sourceProvider") != "Supercell" ||
            resource.optString("sourceType") != "official_fankit"
        ) return null
        val path = resource.optString("assetPath")
        val checksum = resource.optString("sha256")
        if (!path.matches(Regex("""^images/[0-9a-f]{64}\.webp$""")) ||
            !checksum.matches(Regex("[0-9a-f]{64}")) ||
            path.substringAfterLast('/').removeSuffix(".webp") != checksum
        ) return null
        return path to checksum
    }
}

/** Displays verified local artwork extracted from the APK's embedded pack. */
@Composable
internal fun CocCatalogArtwork(
    item: VillageItem,
    modifier: Modifier = Modifier
) {
    val context = LocalContext.current
    val resolution = remember(item.dataId, item.base, item.level) {
        OfficialCocArtwork.resolve(context, item)
    }
    val artworkFile by produceState<File?>(
        initialValue = null,
        resolution.assetPath,
        resolution.sha256
    ) {
        value = if (resolution.isVerified) {
            kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.IO) {
                CocArtworkBundle.materialize(context, resolution.assetPath, resolution.sha256)
            }
        } else {
            null
        }
    }

    if (artworkFile != null && resolution.isVerified) {
        val imageRequest = remember(artworkFile) {
            ImageRequest.Builder(context)
                .data(artworkFile)
                .memoryCachePolicy(CachePolicy.ENABLED)
                .diskCachePolicy(CachePolicy.ENABLED)
                .build()
        }
        AsyncImage(
            model = imageRequest,
            imageLoader = OfficialCocArtwork.imageLoader(context),
            contentDescription = item.name + (item.level?.let { " — cấp " + it } ?: ""),
            contentScale = ContentScale.Fit,
            modifier = modifier
        )
    } else {
        Box(
            modifier = modifier.semantics {
                contentDescription = if (resolution.isVerified) {
                    item.name + " — đang mở ảnh offline"
                } else if (item.level == null) {
                    item.name + " — chưa có ảnh đại diện đã xác minh"
                } else {
                    item.name + " cấp " + item.level + " — chưa có artwork cấp đã xác minh"
                }
            },
            contentAlignment = Alignment.Center
        ) {
            Text(
                text = if (resolution.isVerified) "…" else "ẢNH\nCHƯA CÓ",
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                fontSize = 8.sp,
                lineHeight = 9.sp
            )
        }
    }
}
