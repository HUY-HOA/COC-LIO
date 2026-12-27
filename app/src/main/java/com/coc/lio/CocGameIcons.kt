package com.coc.lio

import androidx.annotation.DrawableRes
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.size
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.unit.dp
import coil.compose.AsyncImage
import java.util.Locale

@Composable
internal fun CocGameIcon(
    @DrawableRes iconRes: Int,
    modifier: Modifier = Modifier.size(18.dp),
    contentDescription: String? = null
) {
    Image(
        painter = painterResource(iconRes),
        contentDescription = contentDescription,
        modifier = modifier
    )
}

/**
 * Loads the mapped resource icons from the community artwork manifest.
 * Coil handles memory/disk caching; image files are not bundled in the app source or APK.
 */
@Composable
internal fun CocResourceIcon(
    resource: String,
    modifier: Modifier = Modifier.size(18.dp)
) {
    val normalized = resource.trim().lowercase(Locale.ROOT)
    val resourceKey = when (normalized) {
        "gold", "vàng" -> "gold"
        "elixir", "tiên dược" -> "elixir"
        "dark elixir", "hắc tiên dược" -> "dark_elixir"
        "capital gold", "vàng thủ đô" -> "capital_gold"
        "builder gold", "vàng thợ xây" -> "builder_gold"
        "builder elixir", "tiên dược thợ xây" -> "builder_elixir"
        "shiny ore", "quặng sáng" -> "shiny_ore"
        "glowy ore", "quặng phát sáng" -> "glowy_ore"
        "starry ore", "quặng sao" -> "starry_ore"
        "gems", "gem", "ngọc" -> "gems"
        "league medals", "huy chương giải đấu" -> "league_medals"
        "raid medals", "huy chương đột kích" -> "raid_medals"
        "ranked medals", "huy chương xếp hạng" -> "ranked_medals"
        "clan event currency", "tiền sự kiện bang hội" -> "clan_event_currency"
        "medal event soft currency", "huy chương sự kiện thường" -> "medal_event_soft_currency"
        "medal event hard currency", "huy chương sự kiện cao cấp" -> "medal_event_hard_currency"
        "sparky stones", "đá sparky" -> "sparky_stones"
        else -> null
    }

    val context = LocalContext.current
    val artworkUrl = remember(resourceKey) {
        resourceKey?.let { CocArtwork.resourceImageUrl(context, it) }
    }

    if (artworkUrl != null) {
        AsyncImage(
            model = artworkUrl,
            contentDescription = resource,
            contentScale = ContentScale.Fit,
            modifier = modifier
        )
    } else {
        Spacer(modifier = modifier)
    }
}
