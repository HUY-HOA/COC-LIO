package com.coc.lio

import android.content.Context
import androidx.compose.foundation.layout.Box
import androidx.compose.runtime.Composable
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
import java.net.URI
import org.json.JSONArray
import org.json.JSONObject

internal data class OfficialArtworkResolution(
    val dataId: Int,
    val requestedLevel: Int?,
    val resolvedLevel: Int?,
    val assetType: String?,
    val verificationStatus: String,
    val url: String? = null,
    val sourceProvider: String? = null,
    val sourceType: String? = null,
    val sourceUrl: String? = null,
    val assetId: Long? = null,
    val title: String? = null
) {
    val isVerified: Boolean
        get() = verificationStatus == "VERIFIED" && !url.isNullOrBlank()
}

/**
 * Resolves only exact item/Base/category/role/level mappings.
 *
 * It intentionally does not fall back to level 1, a neighboring level,
 * an entity portrait, a transformed form, or the first available image.
 */
internal object OfficialCocArtwork {
    private const val MANIFEST_FILE = "coc_official_artwork.json"

    private val allowedHosts = setOf(
        "media.ffycdn.net",
        "sc-clashofclans.zendesk.com",
        "support.supercell.com",
        "clashofclans.inbox.supercell.com"
    )

    private val allowedSourceTypes = setOf(
        "official_fankit",
        "official_supercell_support",
        "official_supercell_blog"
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
                        .directory(File(context.cacheDir, "official-coc-artwork"))
                        .maxSizeBytes(128L * 1024L * 1024L)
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
                }
            }.getOrNull()?.also { cachedManifest = it }
        }
    }

    /**
     * FanKit source URLs may retain the literal "{width}" template token.
     * Replace only that token for URI validation; keep the original URL as provenance.
     */
    private fun approvedUrl(value: String?): String? {
        val url = value?.takeIf { it.isNotBlank() } ?: return null
        val parseableUrl = url.replace("{width}", "384")
        val uri = runCatching { URI(parseableUrl) }.getOrNull() ?: return null
        val host = uri.host?.lowercase() ?: return null
        if (!uri.scheme.equals("https", ignoreCase = true) || host !in allowedHosts) return null
        if (uri.userInfo != null || (uri.port != -1 && uri.port != 443) || uri.fragment != null) return null
        if (host == "media.ffycdn.net" && !uri.path.orEmpty().startsWith("/eu/supercell/")) return null
        return url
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

    private fun isAmbiguousMultiLevelTitle(title: String): Boolean =
        Regex("(?i)(?:^|_)(?:level|lvl)_?\\d+(?:_\\d+)+$").containsMatchIn(title)

    private fun isTransformedFormTitle(title: String): Boolean {
        val normalized = title.lowercase()
        return normalized.contains("druid") && normalized.contains("bear") ||
            normalized.contains("transformed_form") ||
            normalized.contains("transformedform")
    }

    internal fun resolveFromManifest(
        manifest: JSONObject?,
        dataId: Int,
        expectedBase: String,
        expectedCategory: String,
        requestedLevel: Int?
    ): OfficialArtworkResolution {
        val itemRecord = manifest
            ?.optJSONObject("items")
            ?.optJSONObject(dataId.toString())
            ?: return OfficialArtworkResolution(dataId, requestedLevel, null, null, "NOT_AVAILABLE")

        val normalizedBase = expectedBase.trim().lowercase()
        val manifestBase = itemRecord.optString("base").trim().lowercase()
        val manifestCategory = itemRecord.optString("category").trim().lowercase()
        if (normalizedBase !in setOf("home", "builder") ||
            manifestBase != normalizedBase ||
            manifestCategory.isBlank() ||
            manifestCategory != expectedCategory.trim().lowercase()
        ) {
            return OfficialArtworkResolution(
                dataId, requestedLevel, null, null, "INVALID_MAPPING"
            )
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
                val hasLevel = image.has("level") && !image.isNull("level")
                val roleMatches = if (requestedLevel == null) {
                    !hasLevel && image.optString("assetType") == "ENTITY_ICON"
                } else {
                    hasLevel &&
                        image.optInt("level", -1) == requestedLevel &&
                        image.optString("assetType") == "LEVEL_ARTWORK" &&
                        image.optString("progressionType", "NORMAL") == "NORMAL" &&
                        !isAmbiguousMultiLevelTitle(image.optString("title")) &&
                        !isTransformedFormTitle(image.optString("title"))
                }
                roleMatches && image.optString("verificationStatus") == "VERIFIED"
            }
            ?: return OfficialArtworkResolution(
                dataId = dataId,
                requestedLevel = requestedLevel,
                resolvedLevel = null,
                assetType = null,
                verificationStatus = if (requestedLevel == null) "NO_ENTITY_ICON" else "MISSING_LEVEL_ARTWORK"
            )

        val title = selected.optString("title").takeIf { it.isNotBlank() }
        val declaredBase = title?.let(::titleBase)
        if (declaredBase != null && declaredBase != normalizedBase) {
            return OfficialArtworkResolution(
                dataId = dataId,
                requestedLevel = requestedLevel,
                resolvedLevel = null,
                assetType = selected.optString("assetType").takeIf { it.isNotBlank() },
                verificationStatus = "INVALID_MAPPING",
                title = title
            )
        }

        val sourceProvider = selected.optString("sourceProvider").takeIf { it.isNotBlank() }
        val sourceType = selected.optString("sourceType").takeIf { it.isNotBlank() }
        val sourceUrl = approvedUrl(selected.optString("sourceUrl"))
        val url = approvedUrl(selected.optString("url"))
        val verificationStatus = selected.optString("verificationStatus")

        if (sourceProvider != "Supercell" ||
            sourceType == null ||
            sourceType !in allowedSourceTypes ||
            sourceUrl == null ||
            url == null ||
            verificationStatus != "VERIFIED"
        ) {
            return OfficialArtworkResolution(
                dataId = dataId,
                requestedLevel = requestedLevel,
                resolvedLevel = null,
                assetType = selected.optString("assetType").takeIf { it.isNotBlank() },
                verificationStatus = "INVALID_SOURCE",
                sourceProvider = sourceProvider,
                sourceType = sourceType,
                sourceUrl = sourceUrl,
                assetId = selected.optLong("assetId", -1L).takeIf { it > 0L },
                title = title
            )
        }

        val resolvedLevel = if (selected.isNull("level")) null else selected.optInt("level")
        return OfficialArtworkResolution(
            dataId = dataId,
            requestedLevel = requestedLevel,
            resolvedLevel = resolvedLevel,
            assetType = selected.optString("assetType"),
            verificationStatus = "VERIFIED",
            url = url,
            sourceProvider = sourceProvider,
            sourceType = sourceType,
            sourceUrl = sourceUrl,
            assetId = selected.optLong("assetId", -1L).takeIf { it > 0L },
            title = title
        )
    }

    fun resolve(context: Context, item: VillageItem): OfficialArtworkResolution {
        val catalogEntry = CocUpgradeCatalog.all(context)[item.dataId]
            ?: return OfficialArtworkResolution(
                item.dataId, item.level, null, null, "INVALID_MAPPING"
            )

        if (catalogEntry.base != item.base) {
            return OfficialArtworkResolution(
                item.dataId, item.level, null, null, "INVALID_MAPPING"
            )
        }

        return resolveFromManifest(
            manifest = manifest(context),
            dataId = item.dataId,
            expectedBase = catalogEntry.base,
            expectedCategory = catalogEntry.category,
            requestedLevel = item.level
        )
    }

    fun imageUrl(context: Context, item: VillageItem): String? =
        resolve(context, item).takeIf { it.isVerified }?.url

    fun resourceImageUrl(context: Context, resourceKey: String): String? =
        approvedUrl(
            manifest(context)
                ?.optJSONObject("resources")
                ?.optString(resourceKey)
        )
}

/**
 * Shows exact official artwork. Missing or invalid artwork uses a neutral,
 * accessible placeholder while preserving the requested image bounds.
 */
@Composable
internal fun CocCatalogArtwork(
    item: VillageItem,
    modifier: Modifier = Modifier
) {
    val context = LocalContext.current
    val resolution = remember(item.dataId, item.base, item.level) {
        OfficialCocArtwork.resolve(context, item)
    }

    if (resolution.isVerified && resolution.url != null) {
        val imageRequest = remember(resolution.url) {
            ImageRequest.Builder(context)
                .data(resolution.url)
                .memoryCachePolicy(CachePolicy.ENABLED)
                .diskCachePolicy(CachePolicy.ENABLED)
                .networkCachePolicy(CachePolicy.ENABLED)
                .build()
        }
        AsyncImage(
            model = imageRequest,
            imageLoader = OfficialCocArtwork.imageLoader(context),
            contentDescription = buildString {
                append(item.name)
                item.level?.let { append(" — cấp $it") }
                append(" — ")
                append(resolution.assetType)
            },
            contentScale = ContentScale.Fit,
            modifier = modifier
        )
    } else {
        Box(
            modifier = modifier.semantics {
                contentDescription = if (item.level == null) {
                    "${item.name} — chưa có ảnh đại diện đã xác minh"
                } else {
                    "${item.name} cấp ${item.level} — chưa có artwork cấp đã xác minh"
                }
            },
            contentAlignment = Alignment.Center
        ) {
            Text(
                text = "ẢNH\nCHƯA CÓ",
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                fontSize = 8.sp,
                lineHeight = 9.sp
            )
        }
    }
}
