package com.coc.lio.data

import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class CocVillageMaxPlanTest {
    @Test
    fun multipliesBuildingUpgradeCostsByTheNumberOfCopies() {
        val entry = testEntry(
            id = 1001,
            category = "defense",
            levels = listOf(
                testLevel(1),
                testLevel(2, 100L, "Gold", 86_400L),
                testLevel(3, 200L, "Gold", 172_800L)
            )
        )
        val summary = calculate(
            item = testItem(dataId = 1001, tab = "buildings", level = 1, count = 3),
            entry = entry
        )

        assertEquals(900L, summary.resources["Gold"])
        assertEquals(777_600L, summary.durationSeconds)
        assertEquals(3, summary.ownedCopies)
        assertEquals(3, summary.remainingCopies)
        assertEquals(3, summary.lines.single().quantity)
        assertEquals(3, summary.categories.single().trackedCopies)
        assertEquals(0, summary.categories.single().maxedCopies)
    }

    @Test
    fun doesNotMultiplyResearchCostsByTheNumberOfTroopsInTheVillageExport() {
        val entry = testEntry(
            id = 1002,
            category = "troop",
            levels = listOf(
                testLevel(1),
                testLevel(2, 100L, "Elixir", 86_400L),
                testLevel(3, 200L, "Elixir", 172_800L)
            )
        )
        val summary = calculate(
            item = testItem(dataId = 1002, tab = "army", level = 1, count = 40),
            entry = entry
        )

        assertEquals(300L, summary.resources["Elixir"])
        assertEquals(259_200L, summary.durationSeconds)
        assertEquals(1, summary.ownedCopies)
        assertEquals(1, summary.remainingCopies)
        assertEquals(1, summary.lines.single().quantity)
        assertEquals(1, summary.categories.single().trackedCopies)
    }

    @Test
    fun subtractsOneAlreadyPaidUpgradeAndAddsItsRemainingTimer() {
        val entry = testEntry(
            id = 1003,
            category = "defense",
            levels = listOf(
                testLevel(1),
                testLevel(2, 100L, "Gold", 86_400L),
                testLevel(3, 200L, "Gold", 172_800L)
            )
        )
        val summary = calculate(
            item = testItem(
                dataId = 1003,
                tab = "buildings",
                level = 1,
                count = 2,
                timerSeconds = 86_400L
            ),
            entry = entry,
            snapshotTimestamp = 100L,
            nowSeconds = 130L
        )

        // cnt=2 means two idle copies; timer adds a third upgrading copy.
        assertEquals(800L, summary.resources["Gold"])
        assertEquals(777_570L, summary.durationSeconds)
        assertEquals(3, summary.ownedCopies)
        assertEquals(3, summary.lines.single().quantity)
        assertTrue(summary.lines.single().upgradeInProgress)
    }

    @Test
    fun timerOnlyBuildingRowRepresentsOneCopyWithoutDoubleCountingDefaultCount() {
        val entry = testEntry(
            id = 1006,
            category = "defense",
            levels = listOf(
                testLevel(1),
                testLevel(2, 100L, "Gold", 86_400L),
                testLevel(3, 200L, "Gold", 172_800L)
            )
        )
        val summary = calculate(
            item = testItem(
                dataId = 1006,
                tab = "buildings",
                level = 1,
                count = 1,
                timerSeconds = 86_400L,
                hasExplicitCount = false
            ),
            entry = entry,
            snapshotTimestamp = 100L,
            nowSeconds = 130L
        )

        assertEquals(200L, summary.resources["Gold"])
        assertEquals(259_170L, summary.durationSeconds)
        assertEquals(1, summary.ownedCopies)
        assertEquals(1, summary.lines.single().quantity)
    }

    @Test
    fun reportsHighestTownHallAndLaboratoryRequirementsAcrossRemainingLevels() {
        val entry = testEntry(
            id = 1007,
            category = "troop",
            levels = listOf(
                testLevel(1),
                testLevel(
                    2, 100L, "Elixir", 86_400L,
                    requirements = mapOf("townHallRequired" to 17, "laboratoryRequired" to 10)
                ),
                testLevel(
                    3, 200L, "Elixir", 172_800L,
                    requirements = mapOf("townHallRequired" to 18, "laboratoryRequired" to 11)
                )
            )
        )
        val summary = calculate(
            item = testItem(dataId = 1007, tab = "army", level = 1, count = 1),
            entry = entry
        )

        val requirements = summary.lines.single().requirements.associate { it.label to it.level }
        assertEquals(18, requirements["Nhà chính"])
        assertEquals(11, requirements["Phòng thí nghiệm"])
    }

    @Test
    fun reportsMissingUpgradeLevelsAndDoesNotCountUnconfirmedItems() {
        val entry = testEntry(
            id = 1004,
            category = "troop",
            levels = listOf(testLevel(1), testLevel(2, 100L, "Elixir", 86_400L)),
            maxLevel = 3
        )
        val unconfirmedEntry = testEntry(
            id = 1005,
            category = "troop",
            levels = listOf(testLevel(1), testLevel(2, 50L, "Elixir", 43_200L))
        )
        val owned = testItem(dataId = 1004, tab = "army", level = 1, count = 1)
        val unconfirmed = testItem(dataId = 1005, tab = "army", level = 1, count = 0)
        val summary = calculate(
            items = listOf(owned, unconfirmed),
            entry = entry,
            additionalEntries = listOf(unconfirmedEntry)
        )

        assertEquals(listOf(3), summary.lines.single().missingLevels)
        assertEquals(1, summary.incompleteItems)
        assertEquals(1, summary.unconfirmedItems)
    }

    @Test
    fun estimatesHomeBuilderWorkUsingTheActualTwoBuildersInTheImportedVillage() {
        val entry = testEntry(
            id = 1008,
            category = "defense",
            levels = listOf(
                testLevel(1),
                testLevel(2, 100L, "Gold", 86_400L),
                testLevel(3, 200L, "Gold", 172_800L)
            )
        )
        val twoBuilderHuts = testItem(
            dataId = 1000015,
            tab = "buildings",
            level = 1,
            count = 2
        )
        val summary = calculate(
            item = testItem(dataId = 1008, tab = "buildings", level = 1, count = 3),
            entry = entry,
            additionalItems = listOf(twoBuilderHuts)
        )

        assertEquals(2, summary.homeBuilderTotal)
        assertEquals(0, summary.homeBuildersBusy)
        assertEquals(2, summary.homeBuildersFree)
        // Three identical 3-day upgrade chains distributed over two actual builders.
        assertEquals(6L * 86_400L, summary.builderTimeEstimateSeconds ?: -1L)
    }

    @Test
    fun doesNotAssumeFiveBuildersWhenTheExportDoesNotContainBuilderHuts() {
        val entry = testEntry(
            id = 1009,
            category = "defense",
            levels = listOf(testLevel(1), testLevel(2, 100L, "Gold", 86_400L))
        )
        val summary = calculate(
            item = testItem(dataId = 1009, tab = "buildings", level = 1, count = 1),
            entry = entry
        )

        assertEquals(null, summary.homeBuilderTotal)
        assertEquals(null, summary.homeBuildersBusy)
        assertEquals(null, summary.homeBuildersFree)
        assertEquals(null, summary.builderTimeEstimateSeconds)
    }

    @Test
    fun gearUpTimerDoesNotAddAHomeBuilderJobToTheCalendarEstimate() {
        val entry = testEntry(
            id = 1010,
            category = "defense",
            levels = listOf(
                testLevel(1),
                testLevel(2, 100L, "Gold", 86_400L),
                testLevel(3, 200L, "Gold", 172_800L)
            )
        )
        val fiveBuilders = testItem(
            dataId = 1000015,
            tab = "buildings",
            level = 1,
            count = 5
        )
        val gearUp = testItem(
            dataId = 1010,
            tab = "buildings",
            level = 1,
            count = 1,
            timerSeconds = 7_200L
        ).copy(gearUp = true)
        val summary = calculate(
            item = gearUp,
            entry = entry,
            additionalItems = listOf(fiveBuilders)
        )

        assertEquals(0, summary.homeBuildersBusy)
        assertEquals(0L, summary.builderTimeEstimateSeconds ?: -1L)
        assertEquals(1, summary.gearUpItems)
    }

    private fun calculate(
        item: VillageItem? = null,
        items: List<VillageItem> = listOfNotNull(item),
        entry: CocUpgradeEntry,
        additionalEntries: List<CocUpgradeEntry> = emptyList(),
        additionalItems: List<VillageItem> = emptyList(),
        snapshotTimestamp: Long = 100L,
        nowSeconds: Long = 100L
    ): CocVillageMaxPlanSummary {
        val snapshot = VillageSnapshot(
            tag = "#TEST",
            timestamp = snapshotTimestamp,
            items = items + additionalItems,
            extras = emptyMap(),
            rawJson = "{}"
        )
        return CocVillageMaxPlanCalculator.calculate(
            snapshot = snapshot,
            base = "home",
            catalog = (listOf(entry) + additionalEntries).associateBy { it.dataId },
            nowSeconds = nowSeconds
        )
    }

    private fun testItem(
        dataId: Int,
        tab: String,
        level: Int,
        count: Int,
        timerSeconds: Long? = null,
        hasExplicitCount: Boolean = true
    ) = VillageItem(
        sectionKey = if (tab == "buildings") "buildings" else "units",
        sectionLabel = if (tab == "buildings") "Công trình" else "Quân đội",
        tab = tab,
        base = "home",
        dataId = dataId,
        level = level,
        count = count,
        timerSeconds = timerSeconds,
        helperCooldownSeconds = null,
        gearUp = false,
        weaponLevel = null,
        details = emptyList(),
        hasExplicitCount = hasExplicitCount
    )

    private fun testEntry(
        id: Int,
        category: String,
        levels: List<CocUpgradeLevel>,
        maxLevel: Int = 3
    ) = CocUpgradeEntry(
        dataId = id,
        id = "test-$id",
        name = "Test $id",
        description = "",
        base = "home",
        category = category,
        rarity = "",
        hero = "",
        maxLevel = maxLevel,
        properties = JSONObject(),
        levels = levels
    )

    private fun testLevel(
        level: Int,
        cost: Long = 0L,
        resource: String = "",
        durationSeconds: Long = 0L,
        requirements: Map<String, Int> = emptyMap()
    ): CocUpgradeLevel {
        val raw = JSONObject().put("level", level)
        if (cost > 0L) {
            raw.put("upgradeCost", cost).put("upgradeCostResource", resource)
        }
        if (durationSeconds > 0L) {
            raw.put(
                "upgradeTime",
                JSONObject()
                    .put("days", durationSeconds / 86_400L)
                    .put("hours", durationSeconds % 86_400L / 3_600L)
                    .put("minutes", durationSeconds % 3_600L / 60L)
                    .put("seconds", durationSeconds % 60L)
            )
        }
        requirements.forEach { (key, value) -> raw.put(key, value) }
        return CocUpgradeLevel(level, raw)
    }
}
