package com.coc.lio

import androidx.compose.foundation.layout.size

import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

/**
 * Kept as a compatibility wrapper for existing call sites.
 * Resource artwork itself is always the original official Supercell image;
 * no Canvas-drawn or vector substitute is rendered.
 */
@Composable
internal fun AnimatedCocResourceIcon(
    resource: String,
    modifier: Modifier = Modifier.size(28.dp)
) {
    CocResourceIcon(resource, modifier)
}
