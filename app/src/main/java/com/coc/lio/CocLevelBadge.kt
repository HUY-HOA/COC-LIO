package com.coc.lio

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

/**
 * Compact Clash-style level marker shared by all village object icons.
 * A missing or invalid JSON level is intentionally rendered as no badge.
 */
@Composable
internal fun CocLevelBadge(
    level: Int?,
    modifier: Modifier = Modifier
) {
    val value = level?.takeIf { it > 0 } ?: return
    val digits = value.toString().length
    val badgeWidth = when {
        digits == 1 -> 18.dp
        digits == 2 -> 22.dp
        else -> 26.dp
    }
    val textSize = when {
        digits >= 3 -> 7.sp
        digits == 2 -> 8.sp
        else -> 9.sp
    }
    val shape = RoundedCornerShape(5.dp)

    Box(
        modifier = modifier
            .width(badgeWidth)
            .height(17.dp)
            .shadow(2.dp, shape)
            .background(Color(0xFF65370F), shape)
            .border(1.dp, Color(0xFFFFD166), shape),
        contentAlignment = Alignment.Center
    ) {
        Text(
            text = value.toString(),
            color = Color(0xFFFFF2C7),
            fontSize = textSize,
            fontWeight = FontWeight.Black,
            textAlign = TextAlign.Center,
            maxLines = 1
        )
    }
}
