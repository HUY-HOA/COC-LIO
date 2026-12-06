package com.coc.lio.data

/**
 * One owned village item (or a group of identical buildings) and its remaining
 * upgrade plan from the imported level to the current game maximum.
 */
data class CocVillageMaxPlanLine(
    val dataId: Int,
    val name: String,
    val groupLabel: String,
    val currentLevel: Int,
    val targetLevel: Int,
    val quantity: Int,
    val resources: Map<String, Long>,
    val durationSeconds: Long,
    val missingLevels: List<Int>,
    val requirements: List<CocUpgradeRequirement>,
    val assumedCurrentLevel: Boolean,
    val upgradeInProgress: Boolean,
    val upgradeTimerExpired: Boolean
)

data class CocVillageMaxPlanCategory(
    val key: String,
    val label: String,
    val trackedCopies: Int,
    val maxedCopies: Int
)

data class CocVillageMaxPlanSummary(
    val resources: Map<String, Long>,
    /** Cumulative builder/laboratory time, not a calendar-time schedule. */
    val durationSeconds: Long,
    val lines: List<CocVillageMaxPlanLine>,
    val ownedCopies: Int,
    val maxedCopies: Int,
    val unconfirmedItems: Int,
    val itemsWithoutCatalogData: Int,
    val incompleteItems: Int,
    val gearUpItems: Int,
    val categories: List<CocVillageMaxPlanCategory>,
    /** Actual Home Village worker count parsed from Builder's Huts and B.O.B's Hut. */
    val homeBuilderTotal: Int?,
    val homeBuildersBusy: Int?,
    val homeBuildersFree: Int?,
    /** Estimated calendar duration for remaining Home Village builder work only. */
    val builderTimeEstimateSeconds: Long?
) {
    /** Confirmed owned copies that are not yet fully MAX according to this plan. */
    val remainingCopies: Int get() = (ownedCopies - maxedCopies).coerceAtLeast(0)
}

/**
 * Calculates a village-wide "current level -> game MAX" plan from a ClashKing
 * village export and the bundled game catalog.
 *
 * Building/trap/wall counts represent multiple identical structures and are
 * multiplied. Troop counts represent troop quantity, not separate research
 * upgrades, so army items are counted once.
 */
object CocVillageMaxPlanCalculator {
    private data class MutableCategory(
        val key: String,
        val label: String,
        var trackedCopies: Int = 0,
        var maxedCopies: Int = 0
    )

    private val categoryOrder = listOf(
        "buildings", "traps", "army", "heroes", "spells", "pets", "guardians", "equipment", "squads", "helpers"
    )
    private val homeBuilderWorkSections = setOf("buildings", "traps", "heroes", "pets")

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

    fun calculate(
        snapshot: VillageSnapshot,
        base: String,
        catalog: Map<Int, CocUpgradeEntry>,
        nowSeconds: Long
    ): CocVillageMaxPlanSummary {
        val totals = linkedMapOf<String, Long>()
        val lines = mutableListOf<CocVillageMaxPlanLine>()
        val categories = linkedMapOf<String, MutableCategory>()
        val homeBuilderFutureJobs = mutableListOf<Long>()
        var ownedCopies = 0
        var maxedCopies = 0
        var unconfirmedItems = 0
        var itemsWithoutCatalogData = 0
        var incompleteItems = 0
        var gearUpItems = 0

        snapshot.items.asSequence()
            .filter { it.base == base }
            .forEach { item ->
                val recordedTimer = item.timerSeconds?.takeIf { it > 0L }
                // cnt is idle copies; timer adds one further copy being upgraded.
                // Without cnt, a timer row already represents its single running copy.
                val quantity = if (item.tab == "buildings") {
                    if (item.hasExplicitCount) {
                        item.count.coerceAtLeast(0) + if (recordedTimer != null) 1 else 0
                    } else {
                        1
                    }
                } else {
                    1
                }
                val entry = catalog[item.dataId]
                if (entry == null) {
                    if (item.count > 0 || (item.timerSeconds ?: 0L) > 0L) {
                        itemsWithoutCatalogData += 1
                    }
                    return@forEach
                }

                val ownershipConfirmed = if (entry.category == "hero-equipment") {
                    item.hasConfirmedEquipmentOwnership
                } else {
                    item.count > 0 || recordedTimer != null
                }
                if (!ownershipConfirmed || item.properties["catalogOnly"] == "true") {
                    unconfirmedItems += 1
                    return@forEach
                }
                if (entry.levels.isEmpty()) {
                    incompleteItems += 1
                    return@forEach
                }

                val firstLevel = entry.firstAvailableLevel
                val targetLevel = CocUpgradeCatalog.currentMaxLevel(entry).coerceAtLeast(firstLevel)
                val hasLevel = item.level != null
                val currentLevel = (item.level ?: firstLevel).coerceIn(firstLevel, targetLevel)
                ownedCopies += quantity

                val (categoryKey, categoryLabel) = category(item)
                val categoryProgress = categories.getOrPut(categoryKey) {
                    MutableCategory(categoryKey, categoryLabel)
                }
                categoryProgress.trackedCopies += quantity

                val missing = CocUpgradeCatalog.missingLevels(entry, currentLevel, targetLevel)
                var itemIncomplete = missing.isNotEmpty()
                val requirements = entry.levels
                    .filter { it.level > currentLevel && it.level <= targetLevel }
                    .flatMap { level -> CocUpgradeCatalog.nextRequirements(entry, level.level, catalog) }
                    .groupBy { it.label }
                    .map { (_, values) -> values.maxBy { it.level } }
                    .sortedBy { it.label }

                val regularTotals = CocUpgradeCatalog.upgradeTotals(entry, currentLevel, targetLevel)

                // Only Home Village buildings, traps, heroes and pets consume Home Village builders.
                // A row with a timer represents one currently assigned copy; cnt represents idle copies.
                if (base == "home" && item.sectionKey in homeBuilderWorkSections && !item.gearUp) {
                    val runningCopyCount = if (recordedTimer != null) 1 else 0
                    val idleCopies = (quantity - runningCopyCount).coerceAtLeast(0)
                    val paidLevelDuration = if (item.isUpgradeRunning && hasLevel) {
                        entry.level(currentLevel + 1)?.durationSeconds() ?: 0L
                    } else {
                        0L
                    }
                    val runningCopyFutureDuration =
                        (regularTotals.durationSeconds - paidLevelDuration).coerceAtLeast(0L)
                    if (runningCopyCount > 0 && runningCopyFutureDuration > 0L) {
                        homeBuilderFutureJobs += runningCopyFutureDuration
                    }
                    repeat(idleCopies) {
                        if (regularTotals.durationSeconds > 0L) {
                            homeBuilderFutureJobs += regularTotals.durationSeconds
                        }
                    }
                }

                val lineResources = regularTotals.resources.mapValuesTo(linkedMapOf()) {
                    safeMultiply(it.value, quantity.toLong())
                }
                var lineDuration = safeMultiply(regularTotals.durationSeconds, quantity.toLong())

                val upgradeInProgress = item.isUpgradeRunning
                val remainingTimerSeconds = recordedTimer?.let {
                    item.remainingSecondsAt(snapshot.timestamp, nowSeconds)
                } ?: 0L
                if (recordedTimer != null && upgradeInProgress) {
                    // Only one currently upgrading copy has paid the next-level cost.
                    val nextLevel = entry.level(currentLevel + 1)
                    if (!hasLevel) {
                        // Without lvl, the paid upgrade level cannot be identified safely.
                        itemIncomplete = true
                    } else if (nextLevel != null) {
                        val cost = nextLevel.cost()
                        val resource = nextLevel.resource()
                        if (cost > 0L && resource.isNotBlank()) addAmount(lineResources, resource, -cost)
                        nextLevel.oreCosts().forEach { (resourceName, amount) ->
                            addAmount(lineResources, resourceName, -amount)
                        }
                        lineDuration = (lineDuration - nextLevel.durationSeconds()).coerceAtLeast(0L)
                    }
                    lineDuration = safeAdd(lineDuration, remainingTimerSeconds)
                } else if (recordedTimer != null && item.isGearUpRunning) {
                    // Gear-up is not part of the ordinary level-to-MAX progression.
                    gearUpItems += 1
                }
                if (itemIncomplete) incompleteItems += 1

                if (currentLevel >= targetLevel && lineDuration == 0L && lineResources.isEmpty()) {
                    maxedCopies += quantity
                    categoryProgress.maxedCopies += quantity
                    return@forEach
                }

                val groupLabel = if (item.tab == "buildings") {
                    "Công trình, phòng thủ và bẫy"
                } else {
                    "Quân lính, thần chú và anh hùng"
                }
                val line = CocVillageMaxPlanLine(
                    dataId = item.dataId,
                    name = entry.localizedName.ifBlank { item.name },
                    groupLabel = groupLabel,
                    currentLevel = currentLevel,
                    targetLevel = targetLevel,
                    quantity = quantity,
                    resources = lineResources.filterValues { it > 0L },
                    durationSeconds = lineDuration,
                    missingLevels = missing,
                    requirements = requirements,
                    assumedCurrentLevel = !hasLevel,
                    upgradeInProgress = upgradeInProgress,
                    upgradeTimerExpired = upgradeInProgress && remainingTimerSeconds == 0L
                )
                lines += line
                line.resources.forEach { (resource, amount) ->
                    addAmount(totals, resource, amount)
                }
            }

        val homeBuilderTotal = snapshot.homeBuilderTotal.takeIf { base == "home" }
        val homeBuildersBusy = if (base == "home" && homeBuilderTotal != null) {
            snapshot.homeBuildersBusyAt(nowSeconds)
        } else {
            null
        }
        val homeBuildersFree = if (homeBuilderTotal != null && homeBuildersBusy != null) {
            (homeBuilderTotal - homeBuildersBusy).coerceAtLeast(0)
        } else {
            null
        }
        val activeHomeBuilderTimers = if (base == "home") {
            snapshot.items.asSequence()
                .filter { item ->
                    item.base == "home" &&
                        item.sectionKey in homeBuilderWorkSections &&
                        item.isUpgradeRunning &&
                        item.isTimerActive(snapshot.timestamp, nowSeconds)
                }
                .map { it.remainingSecondsAt(snapshot.timestamp, nowSeconds) }
                .filter { it > 0L }
                .toList()
        } else {
            emptyList()
        }
        val builderTimeEstimateSeconds = homeBuilderTotal?.takeIf { it > 0 }?.let { count ->
            estimateBuilderCalendarSeconds(count, activeHomeBuilderTimers, homeBuilderFutureJobs)
        }

        return CocVillageMaxPlanSummary(
            resources = totals,
            durationSeconds = lines.fold(0L) { sum, line -> safeAdd(sum, line.durationSeconds) },
            lines = lines.sortedWith(compareBy<CocVillageMaxPlanLine> { it.groupLabel }.thenBy { it.name }),
            ownedCopies = ownedCopies,
            maxedCopies = maxedCopies,
            unconfirmedItems = unconfirmedItems,
            itemsWithoutCatalogData = itemsWithoutCatalogData,
            incompleteItems = incompleteItems,
            gearUpItems = gearUpItems,
            homeBuilderTotal = homeBuilderTotal,
            homeBuildersBusy = homeBuildersBusy,
            homeBuildersFree = homeBuildersFree,
            builderTimeEstimateSeconds = builderTimeEstimateSeconds,
            categories = categories.values
                .sortedWith(compareBy<MutableCategory> {
                    categoryOrder.indexOf(it.key).let { index -> if (index < 0) Int.MAX_VALUE else index }
                }.thenBy { it.label })
                .map {
                    CocVillageMaxPlanCategory(
                        key = it.key,
                        label = it.label,
                        trackedCopies = it.trackedCopies,
                        maxedCopies = it.maxedCopies
                    )
                }
        )
    }

    /**
     * Reserves builders already working, then distributes each remaining building-upgrade chain
     * to the currently least-loaded builder. This is an estimate, not an in-game completion promise.
     */
    private fun estimateBuilderCalendarSeconds(
        builderCount: Int,
        activeTimerDurations: List<Long>,
        futureJobDurations: List<Long>
    ): Long {
        if (builderCount <= 0) return 0L
        val workerLoads = LongArray(builderCount)

        fun assign(durationSeconds: Long) {
            if (durationSeconds <= 0L) return
            var leastLoaded = 0
            for (index in 1 until workerLoads.size) {
                if (workerLoads[index] < workerLoads[leastLoaded]) leastLoaded = index
            }
            workerLoads[leastLoaded] = safeAdd(workerLoads[leastLoaded], durationSeconds)
        }

        activeTimerDurations.sortedDescending().forEach(::assign)
        futureJobDurations.sortedDescending().forEach(::assign)
        return workerLoads.maxOrNull() ?: 0L
    }

    private fun addAmount(target: MutableMap<String, Long>, key: String, amount: Long) {
        if (key.isBlank() || amount == 0L) return
        val next = safeAdd(target[key] ?: 0L, amount)
        if (next > 0L) target[key] = next else target.remove(key)
    }

    private fun safeMultiply(value: Long, multiplier: Long): Long {
        if (value <= 0L || multiplier <= 0L) return 0L
        return if (value > Long.MAX_VALUE / multiplier) Long.MAX_VALUE else value * multiplier
    }

    private fun safeAdd(first: Long, second: Long): Long {
        if (second > 0L && first > Long.MAX_VALUE - second) return Long.MAX_VALUE
        if (second < 0L && first < Long.MIN_VALUE - second) return Long.MIN_VALUE
        return first + second
    }
}
