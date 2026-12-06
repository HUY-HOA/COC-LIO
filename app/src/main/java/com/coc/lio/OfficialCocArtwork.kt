package com.coc.lio

import android.content.Context
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Spacer
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import com.coc.lio.data.VillageItem

/**
 * Resolves official Supercell art in priority order: exact FanKit level, FanKit base alias,
 * then a locally bundled official Support/News image for FanKit gaps. No remote runtime
 * download, generated illustration, or third-party image is used.
 */
internal object OfficialCocArtwork {
    fun drawableResourceId(context: Context, item: VillageItem): Int {
        val names = buildList {
            item.level?.let { level ->
                add("coc_official_fankit_${item.dataId}_lvl$level")
            }
            add("coc_official_fankit_${item.dataId}")
            add("coc_official_${item.dataId}")
        }
        return names.firstNotNullOfOrNull { name ->
            context.resources.getIdentifier(name, "drawable", context.packageName)
                .takeIf { it != 0 }
        } ?: 0
    }
}

/**
 * Displays the original Supercell image at its original aspect ratio.
 * Items without an exact official image remain empty instead of showing vector art.
 */
@Composable
internal fun CocCatalogArtwork(
    item: VillageItem,
    modifier: Modifier = Modifier
) {
    val context = LocalContext.current
    val artworkRes = remember(item.dataId, item.level) {
        OfficialCocArtwork.drawableResourceId(context, item)
    }

    if (artworkRes != 0) {
        Image(
            painter = painterResource(artworkRes),
            contentDescription = item.name,
            contentScale = ContentScale.Fit,
            modifier = modifier
        )
    } else {
        Spacer(modifier = modifier)
    }
}
