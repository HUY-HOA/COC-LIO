package com.coc.lio

import android.content.Context
import android.net.Uri
import androidx.compose.foundation.layout.Spacer
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import coil.compose.AsyncImage
import com.coc.lio.data.VillageItem
import org.json.JSONObject

/**
 * Loads mapped game artwork from the community asset manifest.
 * Game image binaries are not bundled in the APK; app branding and UI vectors remain local.
 */
internal object CocArtwork {
    private const val MANIFEST_FILE = "coc_artwork.json"
    private const val ALLOWED_HOST = "assets.clashk.ing"

    @Volatile
    private var cachedManifest: JSONObject? = null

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
        val uri = Uri.parse(url)
        val host = uri.host?.lowercase() ?: return null
        val path = uri.path.orEmpty()
        if (!uri.scheme.equals("https", ignoreCase = true) || host != ALLOWED_HOST) return null
        if (!path.startsWith("/") || path.contains("..")) return null
        return url
    }

    fun imageUrl(context: Context, item: VillageItem): String? {
        val itemRecord = manifest(context)
            ?.optJSONObject("items")
            ?.optJSONObject(item.dataId.toString())
            ?: return null
        val images = itemRecord.optJSONArray("images") ?: return null

        var levelOneOrBase: String? = null
        var firstAvailable: String? = null
        for (index in 0 until images.length()) {
            val image = images.optJSONObject(index) ?: continue
            val url = approvedUrl(image.optString("url").takeIf { it.isNotBlank() }) ?: continue
            if (firstAvailable == null) firstAvailable = url

            if (image.isNull("level")) {
                levelOneOrBase = url
            } else {
                val level = image.optInt("level", -1)
                if (item.level != null && level == item.level) return url
                if (level == 1) levelOneOrBase = url
            }
        }
        return levelOneOrBase ?: firstAvailable
    }

    fun resourceImageUrl(context: Context, resourceKey: String): String? =
        approvedUrl(
            manifest(context)
                ?.optJSONObject("resources")
                ?.optString(resourceKey)
        )
}

/**
 * Displays the matched original artwork without cropping or modifying it.
 * Unknown or unmapped objects remain blank rather than receiving a fabricated icon.
 */
@Composable
internal fun CocCatalogArtwork(
    item: VillageItem,
    modifier: Modifier = Modifier
) {
    val context = LocalContext.current
    val artworkUrl = remember(item.dataId, item.level) {
        CocArtwork.imageUrl(context, item)
    }

    if (artworkUrl != null) {
        AsyncImage(
            model = artworkUrl,
            contentDescription = item.name,
            contentScale = ContentScale.Fit,
            modifier = modifier
        )
    } else {
        Spacer(modifier = modifier)
    }
}
