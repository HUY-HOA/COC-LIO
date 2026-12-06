package com.coc.lio

import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.res.painterResource
import coil.compose.AsyncImage
import com.coc.lio.data.VillageItem

/**
 * Verified original Clash of Clans artwork published by Supercell Support.
 *
 * These URLs point to individual original attachments on Supercell's official
 * Clash of Clans support portal. Artwork is displayed unchanged; Compose only
 * fits the original image inside the available UI bounds.
 *
 * Keep unknown IDs on the neutral local-vector fallback until an exact,
 * individually verifiable official image is found.
 */
internal object OfficialCocArtwork {
    private const val SUPPORT_HOST = "sc-clashofclans.zendesk.com"
    private const val ATTACHMENTS_PATH = "/hc/article_attachments/"

    private val villageItemImages = mapOf(
        // Town Hall 19 — individually published official assets.
        1000105 to "https://sc-clashofclans.zendesk.com/hc/article_attachments/58611139518491", // Guardian Shrine
        1000107 to "https://sc-clashofclans.zendesk.com/hc/article_attachments/58611094815131", // Spiky Tower
        1000108 to "https://sc-clashofclans.zendesk.com/hc/article_attachments/58611094818459", // Firecracker Tower
        1000106 to "https://sc-clashofclans.zendesk.com/hc/article_attachments/58611596200603", // Squad Barracks
        26000153 to "https://sc-clashofclans.zendesk.com/hc/article_attachments/58611139520539", // Heroic Spell

        // Builder Base — individual hero/troop images linked by official Support articles.
        28000003 to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530536905371", // Battle Machine
        28000005 to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530548869659", // Battle Copter
        4000033 to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530570759451", // Beta Minion
        4000034 to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530499033243", // Boxer Giant
        4000035 to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530482532635", // Bomber
        4000037 to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530499728411", // Cannon Cart
        4000041 to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530533191835", // Baby Dragon
        4000042 to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530541956635", // Night Witch
        4000070 to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530554601883", // Hog Glider
        4000106 to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530570946587"  // Electrofire Wizard
    )

    fun imageUrl(item: VillageItem): String? =
        villageItemImages[item.dataId]?.takeIf(::isVerifiedOfficialSupportUrl)

    private fun isVerifiedOfficialSupportUrl(raw: String): Boolean {
        val uri = android.net.Uri.parse(raw)
        return uri.scheme.equals("https", ignoreCase = true) &&
            uri.host.equals(SUPPORT_HOST, ignoreCase = true) &&
            uri.userInfo == null &&
            uri.path.orEmpty().startsWith(ATTACHMENTS_PATH)
    }
}

/**
 * Uses original Supercell artwork for catalog items when a matching official
 * file has been verified. Otherwise preserves the existing local-vector
 * animation as a fallback.
 */
@Composable
internal fun CocCatalogArtwork(
    item: VillageItem,
    fallbackIconRes: Int,
    modifier: Modifier = Modifier
) {
    val imageUrl = OfficialCocArtwork.imageUrl(item)
    if (imageUrl == null) {
        AnimatedCocVillageIcon(
            item = item,
            iconRes = fallbackIconRes,
            modifier = modifier
        )
    } else {
        Box(modifier = modifier) {
            AsyncImage(
                model = imageUrl,
                contentDescription = item.name,
                contentScale = ContentScale.Fit,
                placeholder = painterResource(fallbackIconRes),
                error = painterResource(fallbackIconRes),
                modifier = Modifier.fillMaxSize()
            )
        }
    }
}
