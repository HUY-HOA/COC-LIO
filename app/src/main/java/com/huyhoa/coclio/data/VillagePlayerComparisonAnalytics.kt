package com.huyhoa.coclio.data

/**
 * Latest confirmed JSON snapshot for one player, with progress calculated
 * independently for each base. Missing base data stays null.
 */
data class VillagePlayerComparison(
    val snapshot: VillageSnapshot,
    val homeProgress: VillageBaseProgress?,
    val builderProgress: VillageBaseProgress?,
    val activeUpgradeCount: Int
)

/**
 * Builds a multi-player comparison from the newest saved snapshot per Player Tag.
 * Older snapshots remain in history and are not mixed into the current comparison.
 */
object VillagePlayerComparisonAnalytics {
    fun latestSnapshots(history: List<VillageSnapshot>): List<VillageSnapshot> =
        history.asSequence()
            .filter { it.tag.isNotBlank() }
            .groupBy { it.tag }
            .values
            .mapNotNull { snapshots -> snapshots.maxByOrNull { it.timestamp } }
            .sortedWith(compareByDescending<VillageSnapshot> { it.timestamp }.thenBy { it.tag })

    fun compare(
        history: List<VillageSnapshot>,
        catalog: Map<Int, CocUpgradeEntry>,
        nowSeconds: Long
    ): List<VillagePlayerComparison> =
        latestSnapshots(history).map { snapshot ->
            VillagePlayerComparison(
                snapshot = snapshot,
                homeProgress = if (snapshot.homeItems.isNotEmpty()) {
                    VillageProgressAnalytics.calculate(snapshot, "home", catalog, nowSeconds)
                } else {
                    null
                },
                builderProgress = if (snapshot.builderItems.isNotEmpty()) {
                    VillageProgressAnalytics.calculate(snapshot, "builder", catalog, nowSeconds)
                } else {
                    null
                },
                activeUpgradeCount = snapshot.activeUpgradesAt(nowSeconds).size
            )
        }
}
