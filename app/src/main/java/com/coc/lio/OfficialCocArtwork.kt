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
 * Resolves only exact artwork downloaded from the official Supercell Clash of Clans FanKit
 * or the individually verified official Supercell Support images bundled at build time.
 *
 * The FanKit image is selected for the exact village item and level first. No vector,
 * generated illustration, third-party image, or remote runtime fallback is used.
 */
internal object OfficialCocArtwork {
    fun drawableResourceId(context: Context, item: VillageItem): Int {
        val names = buildList {
            item.level?.let { level ->
                add("coc_official_fankit_${item.dataId}_lvl$level")
            }
            add("coc_official_fankit_${item.dataId}")
            // Previously verified official Support attachments remain a fallback
            // for catalogue entries not represented by a FanKit level image.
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
