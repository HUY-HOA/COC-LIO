package com.coc.lio

import com.coc.lio.R
import androidx.annotation.DrawableRes
import androidx.compose.foundation.Image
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

@Composable
internal fun CocResourceIcon(
    resource: String,
    modifier: Modifier = Modifier.size(18.dp)
) {
    val normalized = resource.trim().lowercase(Locale.ROOT)
    val context = LocalContext.current
    val officialAssetName = when (normalized) {
        "capital gold" -> "coc_official_resource_capital_gold"
        else -> null
    }
    val officialAssetRes = remember(officialAssetName) {
        officialAssetName?.let {
            context.resources.getIdentifier(it, "drawable", context.packageName)
        } ?: 0
    }

    if (officialAssetRes != 0) {
        Image(
            painter = painterResource(officialAssetRes),
            contentDescription = resource,
            modifier = modifier
        )
        return
    }

    val iconRes = when (normalized) {
        "gold" -> R.drawable.coc_resource_gold
        "elixir" -> R.drawable.coc_resource_elixir
        "dark elixir" -> R.drawable.coc_resource_dark_elixir
        "capital gold" -> R.drawable.coc_resource_capital_gold
        "builder gold" -> R.drawable.coc_resource_builder_gold
        "builder elixir" -> R.drawable.coc_resource_builder_elixir
        "shiny ore", "quặng sáng" -> R.drawable.ic_coc_ore_shiny
        "glowy ore", "quặng phát sáng" -> R.drawable.ic_coc_ore_glowy
        "starry ore", "quặng sao" -> R.drawable.ic_coc_ore_starry
        "gold or elixir", "builder gold or builder elixir" -> R.drawable.ic_coc_resource
        else -> R.drawable.ic_coc_resource
    }
    CocGameIcon(iconRes, modifier, resource)
}
