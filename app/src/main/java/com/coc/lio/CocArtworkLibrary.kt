package com.coc.lio

import android.content.Context
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import coil.compose.AsyncImage
import coil.request.CachePolicy
import coil.request.ImageRequest
import java.io.File
import java.util.concurrent.ConcurrentHashMap
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONObject

/**
 * One item from the complete source library embedded in the APK.
 * Paths are source-relative identifiers; assetPath points to the deduplicated
 * optimized WebP payload inside coc_artwork_bundle.zip.
 */
internal data class CocArtworkLibraryAsset(
    val path: String,
    val displayName: String,
    val category: String,
    val assetPath: String,
    val sha256: String,
    val width: Int,
    val height: Int,
    val bytes: Long,
    val animated: Boolean,
    val sourceProvider: String,
    val sourceType: String
) {
    val isValid: Boolean
        get() = path.isNotBlank() &&
            category.isNotBlank() &&
            assetPath.matches(Regex("""^images/[0-9a-f]{64}\.webp$""")) &&
            sha256.matches(Regex("[0-9a-f]{64}")) &&
            assetPath.substringAfterLast('/').removeSuffix(".webp") == sha256 &&
            width > 0 && height > 0
}

/**
 * Read-only index over all bundled artwork categories, including cosmetics.
 * This exposes all packed images to screens without making runtime network calls.
 */
internal object CocArtworkLibrary {
    private const val MANIFEST_ASSET = "coc_artwork_bundle.json"
    @Volatile
    private var cachedAssets: List<CocArtworkLibraryAsset>? = null

    @Volatile
    private var cachedCosmeticIconPaths: Map<String, Map<Int, String>>? = null

    private fun load(context: Context): List<CocArtworkLibraryAsset> {
        cachedAssets?.let { return it }
        return synchronized(this) {
            cachedAssets ?: runCatching {
                val manifest = context.assets.open(MANIFEST_ASSET)
                    .bufferedReader()
                    .use { JSONObject(it.readText()) }
                require(manifest.optInt("schema_version") == 1)
                val library = manifest.optJSONArray("library")
                    ?: error("Artwork library index is missing.")
                buildList(library.length()) {
                    for (index in 0 until library.length()) {
                        val row = library.optJSONObject(index) ?: continue
                        val asset = CocArtworkLibraryAsset(
                            path = row.optString("path"),
                            displayName = row.optString("displayName"),
                            category = row.optString("category"),
                            assetPath = row.optString("assetPath"),
                            sha256 = row.optString("sha256"),
                            width = row.optInt("width"),
                            height = row.optInt("height"),
                            bytes = row.optLong("bytes"),
                            animated = row.optBoolean("animated"),
                            sourceProvider = row.optString("sourceProvider"),
                            sourceType = row.optString("sourceType")
                        )
                        if (asset.isValid) add(asset)
                    }
                }.also { parsed ->
                    val iconIndex = manifest.optJSONObject("cosmetic_icon_index")
                    cachedCosmeticIconPaths = buildMap {
                        for (category in listOf("skins", "sceneries")) {
                            val entries = iconIndex?.optJSONObject(category)
                            put(category, buildMap {
                                entries?.let { objectIndex ->
                                    objectIndex.keys().forEach { id ->
                                        val dataId = id.toIntOrNull()
                                        val path = objectIndex.optString(id).takeIf { it.isNotBlank() }
                                        if (dataId != null && path != null &&
                                            path.startsWith("$category/") &&
                                            path.endsWith("/icon.webp")
                                        ) {
                                            put(dataId, path)
                                        }
                                    }
                                }
                            })
                        }
                    }
                    cachedAssets = parsed
                }
            }.getOrDefault(emptyList())
        }
    }

    fun categories(context: Context): List<String> =
        load(context).map { it.category }.distinct().sorted()

    fun all(context: Context): List<CocArtworkLibraryAsset> =
        load(context)

    fun byCategory(context: Context, category: String): List<CocArtworkLibraryAsset> {
        val key = category.trim().lowercase()
        return load(context).filter { it.category.lowercase() == key }
    }

    fun find(context: Context, sourcePath: String): CocArtworkLibraryAsset? =
        load(context).firstOrNull { it.path == sourcePath }

    /**
     * Returns only the exact item's icon.webp for hero skins and sceneries.
     * Thumbnails and preview images are deliberately never used as fallbacks.
     *
     * itemFolder can be either "amber_half-time_champion" or
     * "skins/amber_half-time_champion".
     */
    fun iconAsset(
        context: Context,
        category: String,
        itemFolder: String
    ): CocArtworkLibraryAsset? {
        val categoryKey = category.trim().lowercase()
        if (categoryKey !in setOf("skins", "sceneries")) return null

        val folder = itemFolder.trim().trim('/')
        if (folder.isBlank() || folder.contains("..") || folder.contains('\\')) return null
        val prefix = if (folder.startsWith("$categoryKey/")) "$folder/"
            else "$categoryKey/$folder/"

        return load(context).firstOrNull { asset ->
            asset.path == prefix + "icon.webp" && asset.category == categoryKey
        }
    }

    /** Resolve only an exact icon.webp by the game's numeric cosmetic data ID. */
    fun iconAssetForId(
        context: Context,
        category: String,
        dataId: Int
    ): CocArtworkLibraryAsset? {
        if (dataId < 0) return null
        val key = category.trim().lowercase()
        if (key !in setOf("skins", "sceneries")) return null
        val assets = load(context)
        val path = cachedCosmeticIconPaths?.get(key)?.get(dataId) ?: return null
        return assets.firstOrNull { it.path == path && it.category == key &&
            it.path.endsWith("/icon.webp") }
    }

    fun localFile(context: Context, asset: CocArtworkLibraryAsset): File? {
        if (!asset.isValid) return null
        return CocArtworkBundle.materialize(context, asset.assetPath, asset.sha256)
    }
}

/** Displays any image in the complete packed library, including cosmetic assets. */
@Composable
internal fun CocArtworkLibraryImage(
    asset: CocArtworkLibraryAsset,
    modifier: Modifier = Modifier,
    contentDescription: String? = asset.displayName
) {
    val context = LocalContext.current
    val localFile by produceState<File?>(
        initialValue = null,
        asset.assetPath,
        asset.sha256
    ) {
        value = withContext(Dispatchers.IO) {
            CocArtworkLibrary.localFile(context, asset)
        }
    }
    if (localFile != null) {
        val request = remember(localFile) {
            ImageRequest.Builder(context)
                .data(localFile)
                .memoryCachePolicy(CachePolicy.ENABLED)
                .diskCachePolicy(CachePolicy.ENABLED)
                .build()
        }
        AsyncImage(
            model = request,
            imageLoader = OfficialCocArtwork.imageLoader(context),
            contentDescription = contentDescription,
            contentScale = ContentScale.Fit,
            modifier = modifier
        )
    }
}

/**
 * Displays only the exact skin/scenery icon for the game's numeric data ID.
 * No preview, scenery thumbnail, or full-body artwork fallback is allowed.
 */
@Composable
internal fun CocCosmeticIcon(
    category: String,
    dataId: Int,
    modifier: Modifier = Modifier,
    contentDescription: String? = null
) {
    val context = LocalContext.current
    val asset = remember(category, dataId) {
        CocArtworkLibrary.iconAssetForId(context, category, dataId)
    }
    if (asset != null) {
        CocArtworkLibraryImage(
            asset = asset,
            modifier = modifier,
            contentDescription = contentDescription ?: asset.displayName
        )
    }
}
