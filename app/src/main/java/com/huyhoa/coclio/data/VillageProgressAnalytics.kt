package com.huyhoa.coclio.data

/**
 * Progress is calculated only from owned items confirmed by the imported game
 * export and entries that exist in the bundled upgrade catalog.
 */
data class VillageCategoryProgress(
    val key: String,
    val label: String,
    val trackedCopies: Int,
    val maxedCopies: Int
) {
    val remainingCopies: Int get() = (trackedCopies - maxedCopies).coerceAtLeast(0)
    val percent: Int get() = if (trackedCopies <= 0) 0
        else ((maxedCopies.toDouble() / trackedCopies.toDouble()) * 100.0).toInt().coerceIn(0, 100)
}

data class VillageBaseProgress(
    val base: String,
    val trackedCopies: Int,
    val maxedCopies: Int,
    val remainingCopies: Int,
    val activeUpgrades: Int,
    val cumulativeTimeLeftSeconds: Long,
    val unconfirmedItems: Int,
    val unknownCatalogItems: Int,
    val incompleteItems: Int,
    val categories: List<VillageCategoryProgress>
) {
    val percent: Int get() = if (trackedCopies <= 0) 0
        else ((maxedCopies.toDouble() / trackedCopies.toDouble()) * 100.0).toInt().coerceIn(0, 100)
}

/**
 * Calculates transparent progress metrics from a single exported village snapshot.
 *
 * Building/trap counts use idle copies plus one copy when a timer is present.
 * Troops, spells, heroes and equipment are research/item tracks, not inventory
 * quantities, so they count once. Unknown or unconfirmed catalog entries are
 * exposed as coverage warnings and are not silently treated as MAX or non-MAX.
 */
object VillageProgressAnalytics {
    private data class MutableCategory(
        val key: String,
        val label: String,
        var tracked: Int = 0,
        var maxed: Int = 0
    )

    private val categoryOrder = listOf(
        "buildings", "traps", "army", "heroes", "spells", "pets", "guardians", "equipment", "squads", "helpers"
    )

    private fun category(item: VillageItem): Pair<String, String> = when (item.sectionKey) {
        "buildings", "buildings2" -> "buildings" to "Công trình"
        "traps", "traps2" -> "traps" to "Bẫy"
        "units", "units2", "siege_machines" -> "army" to "Quân đội và máy công thành"
        "heroes", "heroes2" -> "heroes" to "Anh hùng"
        "spells" -> "spells" to "Thần chú"
        "pets" -> "pets" to "Linh thú"
        "guardians" -> "guardians" to "Hộ vệ"
        "equipment" -> "equipment" to "Trang bị anh hùng"
        "squads" -> "squads" to "Đội hình Squad"
        "helpers" -> "helpers" to "Trợ thủ"
        else -> "other" to "Khác"
    }

    private fun trackedQuantity(item: VillageItem): Int {
        if (item.tab != "buildings") return 1
        val hasRunningCopy = (item.timerSeconds ?: 0L) > 0L
        return if (item.hasExplicitCount) {
            item.count.coerceAtLeast(0) + if (hasRunningCopy) 1 else 0
        } else {
            1
        }
    }

    fun calculate(
        snapshot: VillageSnapshot,
        base: String,
        catalog: Map<Int, CocUpgradeEntry>,
        nowSeconds: Long
    ): VillageBaseProgress {
        require(base == "home" || base == "builder") { "Căn cứ không hợp lệ." }

        val plan = CocVillageMaxPlanCalculator.calculate(snapshot, base, catalog, nowSeconds)
        val categories = linkedMapOf<String, MutableCategory>()

        snapshot.items.asSequence()
            .filter { it.base == base }
            .forEach { item ->
                val entry = catalog[item.dataId]
                if (entry == null || entry.levels.isEmpty()) return@forEach

                val ownershipConfirmed = if (entry.category == "hero-equipment") {
                    item.hasConfirmedEquipmentOwnership
                } else {
                    item.count > 0 || (item.timerSeconds ?: 0L) > 0L
                }
                if (!ownershipConfirmed || item.properties["catalogOnly"] == "true") return@forEach

                val quantity = trackedQuantity(item).coerceAtLeast(0)
                if (quantity == 0) return@forEach

                val currentLevel = (item.level ?: entry.firstAvailableLevel)
                    .coerceIn(entry.firstAvailableLevel, CocUpgradeCatalog.currentMaxLevel(entry))
                val targetLevel = CocUpgradeCatalog.currentMaxLevel(entry).coerceAtLeast(entry.firstAvailableLevel)
                val (key, label) = category(item)
                val metric = categories.getOrPut(key) { MutableCategory(key, label) }
                metric.tracked += quantity
                if (currentLevel >= targetLevel) metric.maxed += quantity
            }

        val orderedCategories = categories.values
            .sortedWith(compareBy<MutableCategory> {
                categoryOrder.indexOf(it.key).let { index -> if (index < 0) Int.MAX_VALUE else index }
            }.thenBy { it.label })
            .map {
                VillageCategoryProgress(
                    key = it.key,
                    label = it.label,
                    trackedCopies = it.tracked,
                    maxedCopies = it.maxed
                )
            }

        val remainingCopies = plan.lines.sumOf { it.quantity }
        return VillageBaseProgress(
            base = base,
            trackedCopies = plan.ownedCopies,
            maxedCopies = plan.maxedCopies,
            remainingCopies = remainingCopies,
            activeUpgrades = snapshot.activeUpgradesAt(nowSeconds).count { it.base == base },
            cumulativeTimeLeftSeconds = plan.durationSeconds,
            unconfirmedItems = plan.unconfirmedItems,
            unknownCatalogItems = plan.itemsWithoutCatalogData,
            incompleteItems = plan.incompleteItems,
            categories = orderedCategories
        )
    }
}
