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
 * Loads all nine resource icons from the URL-only official Supercell artwork manifest.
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
        else -> null
    }

    val context = LocalContext.current
    val artworkUrl = remember(resourceKey) {
        resourceKey?.let { OfficialCocArtwork.resourceImageUrl(context, it) }
    }

    if (artworkUrl != null) {
        AsyncImage(
            model = artworkUrl,
            imageLoader = OfficialCocArtwork.imageLoader(context),
            contentDescription = resource,
            contentScale = ContentScale.Fit,
            modifier = modifier
        )
    } else {
        Spacer(modifier = modifier)
    }
}
