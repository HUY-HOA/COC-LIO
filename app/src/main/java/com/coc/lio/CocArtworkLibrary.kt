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
     * Selects the representative artwork for a cosmetic preview card.
     *
     * Supercell/ClashKing commonly publish an icon for a skin or scenery rather
     * than a full-size in-game preview. COC-LIO intentionally uses that icon as
     * the preview image. The thumbnail is only a fallback when icon.webp is
     * absent. The lookup is restricted to the exact category and item folder.
     *
     * itemFolder can be either "amber_half-time_champion" or
     * "skins/amber_half-time_champion".
     */
    fun previewAsset(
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

        val exactPaths = listOf(
            prefix + "icon.webp",
            prefix + "thumbnail.webp",
            prefix + "preview.webp"
        )
        val assets = load(context).associateBy { it.path }
        return exactPaths.firstNotNullOfOrNull { assets[it] }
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
 * Cosmetic preview card image. The skin/scenery icon is deliberately used as
 * the preview artwork; thumbnail.webp is only a same-item fallback.
 */
@Composable
internal fun CocCosmeticPreview(
    category: String,
    itemFolder: String,
    modifier: Modifier = Modifier,
    contentDescription: String? = null
) {
    val context = LocalContext.current
    val asset = remember(category, itemFolder) {
        CocArtworkLibrary.previewAsset(context, category, itemFolder)
    }
    if (asset != null) {
        CocArtworkLibraryImage(
            asset = asset,
            modifier = modifier,
            contentDescription = contentDescription ?: asset.displayName
        )
    }
}
