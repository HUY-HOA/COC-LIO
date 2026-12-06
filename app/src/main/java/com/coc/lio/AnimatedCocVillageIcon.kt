package com.coc.lio

import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.unit.dp
import com.coc.lio.data.VillageItem
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.sin

private enum class VillageIconEffect(val color: Color) {
    BUILDING(Color(0xFFFFD166)),
    WALL(Color(0xFFB9C7D9)),
    TRAP(Color(0xFFFF8A65)),
    TROOP(Color(0xFF55D6FF)),
    HERO(Color(0xFFFFC857)),
    SPELL(Color(0xFFB77AFF)),
    PET(Color(0xFF62E6C2)),
    EQUIPMENT(Color(0xFF9EC7FF)),
    GUARDIAN(Color(0xFFFF9EEA)),
    HELPER(Color(0xFFB7F34A))
}

private fun villageIconEffect(item: VillageItem): VillageIconEffect = when {
    item.dataId == 1000010 || item.dataId == 1000033 -> VillageIconEffect.WALL
    item.sectionKey.startsWith("buildings") -> VillageIconEffect.BUILDING
    item.sectionKey.startsWith("traps") -> VillageIconEffect.TRAP
    item.sectionKey == "heroes" || item.sectionKey == "heroes2" -> VillageIconEffect.HERO
    item.sectionKey == "spells" -> VillageIconEffect.SPELL
    item.sectionKey == "pets" -> VillageIconEffect.PET
    item.sectionKey == "equipment" -> VillageIconEffect.EQUIPMENT
    item.sectionKey == "guardians" -> VillageIconEffect.GUARDIAN
    item.sectionKey == "helpers" -> VillageIconEffect.HELPER
    else -> VillageIconEffect.TROOP
}

/**
 * Adds a lightweight, original Kotlin/Canvas animation behind COC-LIO's local
 * neutral vector placeholder. It does not alter or recolor the underlying icon.
 */
@Composable
internal fun AnimatedCocVillageIcon(
    item: VillageItem,
    iconRes: Int,
    modifier: Modifier = Modifier
) {
    val effect = villageIconEffect(item)
    val transition = rememberInfiniteTransition(label = "village-icon-${effect.name}")
    val phase by transition.animateFloat(
        initialValue = 0f,
        targetValue = 1f,
        animationSpec = infiniteRepeatable(
            animation = tween(
                durationMillis = if (effect == VillageIconEffect.SPELL) 1900 else 2600,
                easing = LinearEasing
            )
        ),
        label = "village-icon-phase"
    )

    Box(modifier = modifier, contentAlignment = Alignment.Center) {
        Canvas(Modifier.fillMaxSize()) {
            val minSide = size.minDimension
            val center = Offset(size.width / 2f, size.height / 2f)
            val unit = minSide / 32f
            val orbit = minSide * 0.39f
            val wave = (0.5f + 0.5f * sin(phase * 2f * PI.toFloat())).coerceIn(0f, 1f)
            val accent = effect.color

            drawCircle(
                color = accent.copy(alpha = 0.045f + wave * 0.045f),
                radius = minSide * (0.31f + wave * 0.035f),
                center = center
            )

            when (effect) {
                VillageIconEffect.BUILDING -> {
                    drawCircle(
                        color = accent.copy(alpha = 0.18f + wave * 0.22f),
                        radius = minSide * (0.43f + wave * 0.025f),
                        center = center,
                        style = Stroke(width = 0.8f * unit)
                    )
                    repeat(3) { index ->
                        val angle = phase * 2f * PI.toFloat() + index * (2f * PI.toFloat() / 3f)
                        val point = Offset(
                            center.x + cos(angle) * orbit,
                            center.y + sin(angle) * orbit
                        )
                        drawCircle(accent.copy(alpha = 0.55f + wave * 0.35f), 1.15f * unit, point)
                    }
                }

                VillageIconEffect.WALL -> {
                    val x = size.width * (-0.22f + phase * 1.44f)
                    drawLine(
                        color = accent.copy(alpha = 0.12f + wave * 0.28f),
                        start = Offset(x, size.height * 0.17f),
                        end = Offset(x + minSide * 0.22f, size.height * 0.83f),
                        strokeWidth = 2.0f * unit
                    )
                    drawCircle(
                        color = accent.copy(alpha = 0.16f + wave * 0.12f),
                        radius = minSide * 0.44f,
                        center = center,
                        style = Stroke(width = 0.7f * unit)
                    )
                }

                VillageIconEffect.TRAP -> {
                    repeat(4) { index ->
                        val angle = phase * 2f * PI.toFloat() + index * (PI.toFloat() / 2f)
                        val inner = minSide * 0.30f
                        val outer = minSide * 0.43f
                        drawLine(
                            color = accent.copy(alpha = 0.18f + wave * 0.45f),
                            start = Offset(center.x + cos(angle) * inner, center.y + sin(angle) * inner),
                            end = Offset(center.x + cos(angle) * outer, center.y + sin(angle) * outer),
                            strokeWidth = 1.05f * unit
                        )
                    }
                }

                VillageIconEffect.TROOP -> {
                    val angle = (-0.9f + phase * 1.8f) * PI.toFloat()
                    val start = Offset(
                        center.x + cos(angle) * minSide * 0.40f,
                        center.y + sin(angle) * minSide * 0.40f
                    )
                    val end = Offset(
                        center.x + cos(angle + 0.5f) * minSide * 0.46f,
                        center.y + sin(angle + 0.5f) * minSide * 0.46f
                    )
                    drawLine(
                        color = accent.copy(alpha = 0.12f + wave * 0.42f),
                        start = start,
                        end = end,
                        strokeWidth = 1.5f * unit
                    )
                    drawCircle(
                        color = accent.copy(alpha = 0.18f + wave * 0.14f),
                        radius = minSide * 0.44f,
                        center = center,
                        style = Stroke(width = 0.65f * unit)
                    )
                }

                VillageIconEffect.HERO -> {
                    drawCircle(
                        color = accent.copy(alpha = 0.16f + wave * 0.34f),
                        radius = minSide * (0.37f + wave * 0.07f),
                        center = center,
                        style = Stroke(width = (0.8f + wave) * unit)
                    )
                    repeat(4) { index ->
                        val angle = phase * 2f * PI.toFloat() + index * (PI.toFloat() / 2f)
                        drawCircle(
                            color = accent.copy(alpha = 0.42f + wave * 0.4f),
                            radius = (0.8f + wave * 0.6f) * unit,
                            center = Offset(
                                center.x + cos(angle) * orbit,
                                center.y + sin(angle) * orbit
                            )
                        )
                    }
                }

                VillageIconEffect.SPELL -> {
                    repeat(5) { index ->
                        val angle = -phase * 2f * PI.toFloat() + index * (2f * PI.toFloat() / 5f)
                        val radius = orbit * (0.72f + 0.16f * sin(phase * 2f * PI.toFloat() + index))
                        val point = Offset(
                            center.x + cos(angle) * radius,
                            center.y + sin(angle) * radius
                        )
                        val alpha = 0.32f + 0.58f * abs(sin((phase + index / 5f) * PI.toFloat()))
                        drawCircle(accent.copy(alpha = alpha * 0.28f), 2.4f * unit, point)
                        drawCircle(Color.White.copy(alpha = alpha), 0.75f * unit, point)
                    }
                }

                VillageIconEffect.PET -> {
                    repeat(3) { index ->
                        val rise = (phase + index / 3f) % 1f
                        val point = Offset(
                            center.x + (index - 1) * minSide * 0.20f,
                            size.height * (0.79f - rise * 0.58f)
                        )
                        val alpha = sin(rise * PI.toFloat()).coerceIn(0f, 1f)
                        drawCircle(
                            color = accent.copy(alpha = alpha * 0.65f),
                            radius = (1.0f + alpha) * unit,
                            center = point,
                            style = Stroke(width = 0.8f * unit)
                        )
                    }
                }

                VillageIconEffect.EQUIPMENT -> {
                    val x = size.width * (-0.25f + phase * 1.5f)
                    drawLine(
                        color = accent.copy(alpha = 0.12f + wave * 0.34f),
                        start = Offset(x, size.height * 0.22f),
                        end = Offset(x + minSide * 0.17f, size.height * 0.78f),
                        strokeWidth = 1.4f * unit
                    )
                }

                VillageIconEffect.GUARDIAN -> {
                    drawCircle(
                        color = accent.copy(alpha = 0.2f + wave * 0.26f),
                        radius = minSide * 0.44f,
                        center = center,
                        style = Stroke(width = 1.0f * unit)
                    )
                    val angle = phase * 2f * PI.toFloat()
                    val point = Offset(
                        center.x + cos(angle) * orbit,
                        center.y + sin(angle) * orbit
                    )
                    drawCircle(accent.copy(alpha = 0.72f), 1.7f * unit, point)
                }

                VillageIconEffect.HELPER -> {
                    repeat(4) { index ->
                        val angle = phase * 2f * PI.toFloat() + index * (PI.toFloat() / 2f)
                        val point = Offset(
                            center.x + cos(angle) * orbit,
                            center.y + sin(angle) * orbit
                        )
                        drawCircle(accent.copy(alpha = 0.28f + wave * 0.58f), 1.25f * unit, point)
                    }
                }
            }
        }

        CocGameIcon(
            iconRes = iconRes,
            modifier = Modifier.fillMaxSize(),
            contentDescription = item.name
        )
    }
}
