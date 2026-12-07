package com.coc.lio

import android.content.Context
import androidx.compose.foundation.layout.Spacer
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import coil.ImageLoader
import coil.compose.AsyncImage
import coil.disk.DiskCache
import coil.request.CachePolicy
import coil.request.ImageRequest
import com.coc.lio.data.VillageItem
import java.io.File
import org.json.JSONArray
import org.json.JSONObject
import java.net.URI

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
 * Resolves only exact-level artwork or a level-agnostic entity icon.
 *
 * It intentionally does not fall back to level 1 or to the first available image:
 * a missing level must remain visible to the caller as MISSING_LEVEL_ARTWORK.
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

    private fun approvedUrl(value: String?): String? {
        val url = value?.takeIf { it.isNotBlank() } ?: return null
        val uri = runCatching { URI(url) }.getOrNull() ?: return null
        val host = uri.host?.lowercase() ?: return null
        if (!uri.scheme.equals("https", ignoreCase = true) || host !in allowedHosts) return null
        if (host == "media.ffycdn.net" && !uri.path.orEmpty().startsWith("/eu/supercell/")) return null
        return url
    }

    internal fun resolveFromManifest(
        manifest: JSONObject?,
        dataId: Int,
        requestedLevel: Int?
    ): OfficialArtworkResolution {
        val itemRecord = manifest
            ?.optJSONObject("items")
            ?.optJSONObject(dataId.toString())
            ?: return OfficialArtworkResolution(dataId, requestedLevel, null, null, "NOT_AVAILABLE")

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
                if (requestedLevel == null) {
                    !hasLevel && image.optString("assetType") == "ENTITY_ICON"
                } else {
                    hasLevel &&
                        image.optInt("level", -1) == requestedLevel &&
                        image.optString("assetType") == "LEVEL_ARTWORK"
                }
            }
            ?: return OfficialArtworkResolution(
                dataId = dataId,
                requestedLevel = requestedLevel,
                resolvedLevel = null,
                assetType = null,
                verificationStatus = if (requestedLevel == null) "NO_ENTITY_ICON" else "MISSING_LEVEL_ARTWORK"
            )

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
                title = selected.optString("title").takeIf { it.isNotBlank() }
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
            title = selected.optString("title").takeIf { it.isNotBlank() }
        )
    }

    fun resolve(context: Context, item: VillageItem): OfficialArtworkResolution =
        resolveFromManifest(manifest(context), item.dataId, item.level)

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
 * Shows exact official artwork while preserving its aspect ratio.
 * Missing level art and unmatched IDs remain blank; no other level is substituted.
 */
@Composable
internal fun CocCatalogArtwork(
    item: VillageItem,
    modifier: Modifier = Modifier
) {
    val context = LocalContext.current
    val resolution = remember(item.dataId, item.level) {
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
        Spacer(modifier = modifier)
    }
}
