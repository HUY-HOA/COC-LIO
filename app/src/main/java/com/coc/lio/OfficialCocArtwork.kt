package com.coc.lio

import android.content.Context
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.unit.dp
import coil.compose.AsyncImage
import com.coc.lio.data.VillageItem
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.sin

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
    private const val SUPER_CELL_SUPPORT_HOST = "support.supercell.com"
    private const val ATTACHMENTS_PATH = "/hc/article_attachments/"

    private val villageItemImages = mapOf(
        // Individually published official Support assets (B.O.B and Town Hall 19).
        1000064 to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530518696731", // B.O.B's Hut
        1000071 to "https://support.supercell.com/images/CC_HeroHallLevel1.png?v=1780928813", // Hero Hall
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
        4000038 to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530544660763", // Drop Ship
        4000041 to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530533191835", // Baby Dragon
        4000042 to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530541956635", // Night Witch
        4000070 to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530554601883", // Hog Glider
        4000106 to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530570946587"  // Electrofire Wizard
    )

    fun imageUrl(item: VillageItem): String? =
        villageItemImages[item.dataId]?.takeIf(::isVerifiedOfficialSupportUrl)

    fun drawableResourceId(context: Context, item: VillageItem): Int {
        if (item.dataId !in villageItemImages) return 0
        return context.resources.getIdentifier(
            "coc_official_${item.dataId}",
            "drawable",
            context.packageName
        )
    }

    private fun isVerifiedOfficialSupportUrl(raw: String): Boolean {
        val uri = android.net.Uri.parse(raw)
        val path = uri.path.orEmpty()
        val allowedSupportAttachment =
            uri.host.equals(SUPPORT_HOST, ignoreCase = true) &&
                path.startsWith(ATTACHMENTS_PATH)
        val allowedSupercellImage =
            uri.host.equals(SUPER_CELL_SUPPORT_HOST, ignoreCase = true) &&
                path.startsWith("/images/") &&
                path.endsWith(".png", ignoreCase = true)

        return uri.scheme.equals("https", ignoreCase = true) &&
            uri.userInfo == null &&
            (allowedSupportAttachment || allowedSupercellImage)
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
    val context = LocalContext.current
    val localArtworkRes = remember(item.dataId) {
        OfficialCocArtwork.drawableResourceId(context, item)
    }
    val imageUrl = OfficialCocArtwork.imageUrl(item)

    when {
        localArtworkRes != 0 -> {
            Box(modifier = modifier) {
                OfficialCocArtworkEffects(item, Modifier.fillMaxSize())
                Image(
                    painter = painterResource(localArtworkRes),
                    contentDescription = item.name,
                    contentScale = ContentScale.Fit,
                    modifier = Modifier.fillMaxSize()
                )
            }
        }

        imageUrl != null -> {
            Box(modifier = modifier) {
                OfficialCocArtworkEffects(item, Modifier.fillMaxSize())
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

        else -> {
            AnimatedCocVillageIcon(
                item = item,
                iconRes = fallbackIconRes,
                modifier = modifier
            )
        }
    }
}

@Composable
private fun OfficialCocArtworkEffects(
    item: VillageItem,
    modifier: Modifier = Modifier
) {
    val accent = when {
        item.sectionKey.startsWith("buildings") -> Color(0xFFFFD166)
        item.sectionKey.startsWith("traps") -> Color(0xFFFF8A65)
        item.sectionKey == "heroes" || item.sectionKey == "heroes2" ||
            item.sectionKey == "hero" -> Color(0xFFFFC857)
        item.sectionKey == "spells" -> Color(0xFFB77AFF)
        item.sectionKey == "pets" -> Color(0xFF62E6C2)
        item.sectionKey == "equipment" -> Color(0xFF9EC7FF)
        item.sectionKey == "troops" || item.sectionKey == "units" ||
            item.sectionKey == "units2" || item.sectionKey == "troop" -> Color(0xFF55D6FF)
        else -> Color(0xFFFFD166)
    }
    val transition = rememberInfiniteTransition(label = "official-coc-artwork")
    val phase by transition.animateFloat(
        initialValue = 0f,
        targetValue = 1f,
        animationSpec = infiniteRepeatable(
            animation = tween(durationMillis = 2800, easing = LinearEasing)
        ),
        label = "official-artwork-particles"
    )

    Canvas(modifier) {
        val side = size.minDimension
        val center = Offset(size.width / 2f, size.height / 2f)
        val wave = (0.5f + 0.5f * sin(phase * 2f * PI.toFloat())).coerceIn(0f, 1f)
        val orbit = side * 0.46f
        drawCircle(
            color = accent.copy(alpha = 0.035f + wave * 0.04f),
            radius = side * (0.39f + wave * 0.025f),
            center = center
        )
        drawCircle(
            color = accent.copy(alpha = 0.10f + wave * 0.08f),
            radius = side * (0.455f + wave * 0.008f),
            center = center,
            style = Stroke(width = (0.55f + wave * 0.35f).dp.toPx())
        )
        repeat(4) { index ->
            val angle = phase * 2f * PI.toFloat() + index * (PI.toFloat() / 2f)
            val point = Offset(
                center.x + cos(angle) * orbit,
                center.y + sin(angle) * orbit
            )
            val alpha = (0.22f + 0.62f * abs(
                sin((phase + index / 4f) * 2f * PI.toFloat())
            )).coerceIn(0f, 1f)
            drawCircle(
                color = accent.copy(alpha = alpha * 0.22f),
                radius = side * 0.065f,
                center = point
            )
            drawCircle(
                color = accent.copy(alpha = alpha),
                radius = side * 0.018f,
                center = point
            )
        }
    }
}
