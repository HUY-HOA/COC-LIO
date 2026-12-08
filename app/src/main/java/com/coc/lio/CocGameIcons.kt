package com.coc.lio

import androidx.annotation.DrawableRes
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.size
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.unit.dp
import coil.compose.AsyncImage
import coil.request.CachePolicy
import coil.request.ImageRequest
import java.io.File
import java.util.Locale
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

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

/** Loads official resource icons from the local WebP bundle embedded in the APK. */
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
    val asset = remember(resourceKey) {
        resourceKey?.let { OfficialCocArtwork.resourceAsset(context, it) }
    }
    val imageFile by produceState<File?>(
        initialValue = null,
        asset?.first,
        asset?.second
    ) {
        value = if (asset != null) {
            withContext(Dispatchers.IO) {
                CocArtworkBundle.materialize(context, asset.first, asset.second)
            }
        } else {
            null
        }
    }

    if (imageFile != null) {
        val request = remember(imageFile) {
            ImageRequest.Builder(context)
                .data(imageFile)
                .memoryCachePolicy(CachePolicy.ENABLED)
                .diskCachePolicy(CachePolicy.ENABLED)
                .build()
        }
        AsyncImage(
            model = request,
            imageLoader = OfficialCocArtwork.imageLoader(context),
            contentDescription = resource,
            contentScale = ContentScale.Fit,
            modifier = modifier
        )
    } else {
        Spacer(modifier = modifier)
    }
}
