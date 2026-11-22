package com.huyhoa.coclio

import com.huyhoa.coclio.data.VillageExtraItem
import com.huyhoa.coclio.data.VillageItem
import java.text.Normalizer
import java.util.Locale

internal val JSON_EXPLORER_SECTION_ORDER = listOf(
    // Làng chính
    "buildings", "traps",
    // Căn cứ thợ xây, gồm cả quân đội căn cứ thợ xây
    "buildings2", "traps2", "units2", "heroes2",
    // Quân đội làng chính
    "units", "siege_machines", "heroes", "spells",
    "pets", "guardians", "equipment", "squads", "helpers"
)

/**
 * Pure filtering/sorting logic for the local JSON explorer. Search intentionally
 * ignores Vietnamese diacritics so "nha chinh" can find "Nhà chính".
 */
internal fun filterJsonExplorerItems(
    items: List<VillageItem>,
    selectedBase: String,
    selectedStatus: String,
    query: String,
    sortOrder: String
): List<VillageItem> {
    val normalizedQuery = normalizeJsonExplorerText(query)
    return items.asSequence()
        // Keep timer-bearing rows exclusively on the dedicated Nâng cấp page.
        // The original snapshot and raw JSON remain unchanged.
        .filter { it.timerSeconds == null }
        .filter { selectedBase == "all" || it.base == selectedBase }
        .filter { selectedStatus == "all" || selectedStatus == "idle" }
        .filter { item ->
            if (normalizedQuery.isBlank()) return@filter true
            val searchable = buildString {
                append(item.name).append(' ')
                append(item.sectionLabel).append(' ')
                append(item.sectionKey).append(' ')
                append(item.dataId).append(' ')
                append(item.level ?: "").append(' ')
                append(item.count).append(' ')
                append(item.timerSeconds ?: "").append(' ')
                append(item.helperCooldownSeconds ?: "").append(' ')
                append(item.properties.entries.joinToString(" ") { "${it.key} ${it.value}" }).append(' ')
                append(item.details.joinToString(" "))
            }
            normalizeJsonExplorerText(searchable).contains(normalizedQuery)
        }
        .sortedWith(
            when (sortOrder) {
                "level" -> compareByDescending<VillageItem> { it.level ?: -1 }
                    .thenBy { normalizeJsonExplorerText(it.name) }
                "timer" -> compareBy<VillageItem> { normalizeJsonExplorerText(it.name) }
                else -> compareBy<VillageItem> { normalizeJsonExplorerText(it.name) }
            }
        )
        .toList()
}

internal fun VillageExtraItem.matchesExplorerQuery(query: String): Boolean {
    val normalizedQuery = normalizeJsonExplorerText(query)
    if (normalizedQuery.isBlank()) return true
    val searchable = listOf(
        name,
        sectionLabel,
        sectionKey,
        dataId?.toString().orEmpty(),
        level?.toString().orEmpty(),
        count.toString(),
        value.orEmpty()
    ).joinToString(" ")
    return normalizeJsonExplorerText(searchable).contains(normalizedQuery)
}

internal fun normalizeJsonExplorerText(value: String): String =
    Normalizer.normalize(
        value.lowercase(Locale.ROOT).replace('đ', 'd'),
        Normalizer.Form.NFD
    ).replace(Regex("\\p{M}+"), "")
        .replace(Regex("[^a-z0-9]+"), " ")
        .trim()
