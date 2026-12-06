package com.coc.lio

import androidx.annotation.DrawableRes
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.size
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.unit.dp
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
 * Uses only official Supercell FanKit resource art. No generated or vector
 * Clash resource icon is substituted when an official icon is unavailable.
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
    val artworkRes = remember(resourceKey) {
        if (resourceKey == null) {
            0
        } else {
            val fanKit = context.resources.getIdentifier(
                "coc_official_fankit_resource_$resourceKey",
                "drawable",
                context.packageName
            )
            if (fanKit != 0) fanKit else if (resourceKey == "capital_gold") {
                context.resources.getIdentifier(
                    "coc_official_resource_capital_gold",
                    "drawable",
                    context.packageName
                )
            } else {
                0
            }
        }
    }

    if (artworkRes != 0) {
        Image(
            painter = painterResource(artworkRes),
            contentDescription = resource,
            modifier = modifier
        )
    } else {
        Spacer(modifier = modifier)
    }
}
