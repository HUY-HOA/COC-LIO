package com.coc.lio.data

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
 * Progress metrics are a projection of CocVillageMaxPlanCalculator.
 * Ownership confirmation, copy quantities and MAX status must have one
 * source of truth so resource totals and progress cannot count different sets.
 */
object VillageProgressAnalytics {
    fun calculate(
        snapshot: VillageSnapshot,
        base: String,
        catalog: Map<Int, CocUpgradeEntry>,
        nowSeconds: Long
    ): VillageBaseProgress {
        require(base == "home" || base == "builder") { "Căn cứ không hợp lệ." }

        val plan = CocVillageMaxPlanCalculator.calculate(snapshot, base, catalog, nowSeconds)
        return VillageBaseProgress(
            base = base,
            trackedCopies = plan.ownedCopies,
            maxedCopies = plan.maxedCopies,
            remainingCopies = plan.remainingCopies,
            activeUpgrades = snapshot.activeUpgradesAt(nowSeconds).count { it.base == base },
            cumulativeTimeLeftSeconds = plan.durationSeconds,
            unconfirmedItems = plan.unconfirmedItems,
            unknownCatalogItems = plan.itemsWithoutCatalogData,
            incompleteItems = plan.incompleteItems,
            categories = plan.categories.map { category ->
                VillageCategoryProgress(
                    key = category.key,
                    label = category.label,
                    trackedCopies = category.trackedCopies,
                    maxedCopies = category.maxedCopies
                )
            }
        )
    }
}
