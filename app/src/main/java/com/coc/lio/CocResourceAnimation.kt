package com.coc.lio

import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.size
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.unit.dp
import java.util.Locale
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.sin

private enum class CocResourceAnimationKind(
    val color: Color
) {
    GOLD(Color(0xFFFFD166)),
    ELIXIR(Color(0xFFFF6EC7)),
    DARK_ELIXIR(Color(0xFFB77AFF))
}

/**
 * Draws original local resource artwork on top of a separately animated Canvas.
 * The resource vector itself is never recolored, cropped, or modified.
 */
@Composable
internal fun AnimatedCocResourceIcon(
    resource: String,
    modifier: Modifier = Modifier.size(28.dp)
) {
    val normalized = resource.trim().lowercase(Locale.ROOT)
    val kind = when (normalized) {
        "gold", "builder gold" -> CocResourceAnimationKind.GOLD
        "elixir", "builder elixir" -> CocResourceAnimationKind.ELIXIR
        "dark elixir" -> CocResourceAnimationKind.DARK_ELIXIR
        else -> null
    }

    if (kind == null) {
        CocResourceIcon(resource, modifier)
        return
    }

    val transition = rememberInfiniteTransition(label = "coc-resource-${kind.name}")
    val phase by transition.animateFloat(
        initialValue = 0f,
        targetValue = 1f,
        animationSpec = infiniteRepeatable(
            animation = tween(durationMillis = 2200, easing = LinearEasing)
        ),
        label = "coc-resource-particles"
    )

    Box(
        modifier = modifier,
        contentAlignment = Alignment.Center
    ) {
        Canvas(Modifier.fillMaxSize()) {
            val center = Offset(size.width / 2f, size.height / 2f)
            val unit = size.minDimension / 28f
            val orbitRadius = size.minDimension * 0.39f
            val resourceColor = kind.color

            drawCircle(
                color = resourceColor.copy(alpha = 0.08f),
                radius = size.minDimension * 0.34f,
                center = center
            )

            when (kind) {
                CocResourceAnimationKind.GOLD -> {
                    repeat(5) { index ->
                        val angle = phase * 2.0 * PI + index * (2.0 * PI / 5.0)
                        val point = Offset(
                            x = center.x + cos(angle).toFloat() * orbitRadius,
                            y = center.y + sin(angle).toFloat() * orbitRadius
                        )
                        val shimmer = (
                            0.22f + 0.78f * abs(
                                sin((phase * 2f + index / 5f) * PI.toFloat())
                            )
                        ).coerceIn(0f, 1f)
                        val particleColor = resourceColor.copy(alpha = shimmer)

                        drawCircle(
                            color = particleColor,
                            radius = 1.15f * unit * (0.7f + shimmer * 0.5f),
                            center = point
                        )
                        drawLine(
                            color = particleColor,
                            start = Offset(point.x - 2.0f * unit, point.y),
                            end = Offset(point.x + 2.0f * unit, point.y),
                            strokeWidth = 0.65f * unit
                        )
                        drawLine(
                            color = particleColor,
                            start = Offset(point.x, point.y - 2.0f * unit),
                            end = Offset(point.x, point.y + 2.0f * unit),
                            strokeWidth = 0.65f * unit
                        )
                    }
                }

                CocResourceAnimationKind.ELIXIR -> {
                    repeat(3) { index ->
                        val progress = (phase + index / 3f) % 1f
                        val opacity = sin(progress * PI.toFloat()).coerceIn(0f, 1f)
                        val wobble = sin((progress + index * 0.31f) * 2f * PI.toFloat())
                        val point = Offset(
                            x = center.x + (index - 1) * size.width * 0.20f +
                                wobble * size.width * 0.025f,
                            y = size.height * (0.80f - progress * 0.60f)
                        )
                        val bubbleRadius = (1.15f + opacity * 0.65f) * unit

                        drawCircle(
                            color = resourceColor.copy(alpha = opacity * 0.82f),
                            radius = bubbleRadius,
                            center = point,
                            style = Stroke(width = 0.8f * unit)
                        )
                        drawCircle(
                            color = Color.White.copy(alpha = opacity * 0.72f),
                            radius = 0.42f * unit,
                            center = Offset(
                                point.x - bubbleRadius * 0.28f,
                                point.y - bubbleRadius * 0.28f
                            )
                        )
                    }
                }

                CocResourceAnimationKind.DARK_ELIXIR -> {
                    repeat(4) { index ->
                        val angle = -phase * 2.0 * PI + index * (PI / 2.0)
                        val radius = orbitRadius * if (index % 2 == 0) 1f else 0.76f
                        val point = Offset(
                            x = center.x + cos(angle).toFloat() * radius,
                            y = center.y + sin(angle).toFloat() * radius
                        )
                        val opacity = 0.36f + 0.54f * abs(
                            sin((phase + index / 4f) * 2f * PI.toFloat())
                        )

                        drawCircle(
                            color = resourceColor.copy(alpha = opacity * 0.28f),
                            radius = 3.0f * unit,
                            center = point
                        )
                        drawCircle(
                            color = resourceColor.copy(alpha = opacity),
                            radius = 1.15f * unit,
                            center = point
                        )
                    }
                }
            }
        }

        CocResourceIcon(resource, Modifier.size(20.dp))
    }
}
