package com.coc.lio.data

import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class VillageProgressAnalyticsTest {
    private fun entry(
        id: Int,
        category: String = "building",
        base: String = "home",
        maxLevel: Int = 3
    ): CocUpgradeEntry = CocUpgradeEntry(
        dataId = id,
        id = "test-$id",
        name = "Mục thử nghiệm",
        description = "",
        base = base,
        category = category,
        rarity = "",
        hero = "",
        maxLevel = maxLevel,
        properties = JSONObject(),
        levels = (1..maxLevel).map { level ->
            CocUpgradeLevel(level, JSONObject().put("level", level))
        }
    )

    private fun item(
        id: Int,
        section: String = "buildings",
        tab: String = "buildings",
        base: String = "home",
        level: Int,
        count: Int = 1,
        timer: Long? = null,
        explicitCount: Boolean = false
    ) = VillageItem(
        sectionKey = section,
        sectionLabel = "Mục thử nghiệm",
        tab = tab,
        base = base,
        dataId = id,
        level = level,
        count = count,
        timerSeconds = timer,
        helperCooldownSeconds = null,
        gearUp = false,
        weaponLevel = null,
        details = emptyList(),
        hasExplicitCount = explicitCount
    )

    private fun snapshot(items: List<VillageItem>) = VillageSnapshot(
        tag = "#TEST",
        timestamp = 1_000L,
        items = items,
        extras = emptyMap(),
        rawJson = "{}"
    )

    @Test
    fun buildingProgressCountsIdleCopiesPlusOneUpgradingCopy() {
        val buildingId = 510000
        val village = snapshot(
            listOf(
                item(buildingId, level = 3),
                item(buildingId, level = 2, count = 2, timer = 3_600L, explicitCount = true)
            )
        )

        val progress = VillageProgressAnalytics.calculate(
            village,
            "home",
            mapOf(buildingId to entry(buildingId)),
            nowSeconds = 1_000L
        )

        assertEquals(4, progress.trackedCopies)
        assertEquals(1, progress.maxedCopies)
        assertEquals(3, progress.remainingCopies)
        assertEquals(25, progress.percent)
        assertEquals(1, progress.activeUpgrades)
        assertEquals(4, progress.categories.single().trackedCopies)
        assertEquals(1, progress.categories.single().maxedCopies)
        assertEquals(progress.trackedCopies, progress.categories.sumOf { it.trackedCopies })
        assertEquals(progress.maxedCopies, progress.categories.sumOf { it.maxedCopies })
    }

    @Test
    fun troopInventoryQuantityIsNotCountedAsMultipleResearchTracks() {
        val troopId = 510001
        val troop = item(
            id = troopId,
            section = "units",
            tab = "army",
            level = 2,
            count = 480,
            explicitCount = true
        )

        val progress = VillageProgressAnalytics.calculate(
            snapshot(listOf(troop)),
            "home",
            mapOf(troopId to entry(troopId, category = "troop")),
            nowSeconds = 1_000L
        )

        assertEquals(1, progress.trackedCopies)
        assertEquals(0, progress.maxedCopies)
        assertEquals(1, progress.remainingCopies)
        assertEquals("Quân đội và máy công thành", progress.categories.single().label)
        assertEquals(progress.trackedCopies, progress.categories.sumOf { it.trackedCopies })
        assertEquals(progress.maxedCopies, progress.categories.sumOf { it.maxedCopies })
    }

    @Test
    fun unknownCatalogItemsAreExcludedAndReported() {
        val unknownId = 519999
        val village = snapshot(listOf(item(unknownId, level = 1)))

        val progress = VillageProgressAnalytics.calculate(
            village,
            "home",
            emptyMap(),
            nowSeconds = 1_000L
        )

        assertEquals(0, progress.trackedCopies)
        assertEquals(0, progress.percent)
        assertEquals(1, progress.unknownCatalogItems)
        assertTrue(progress.categories.isEmpty())
    }

    @Test
    fun builderBaseProgressExcludesHomeVillageItems() {
        val homeId = 510002
        val builderId = 510003
        val village = snapshot(
            listOf(
                item(homeId, base = "home", level = 3),
                item(
                    builderId,
                    section = "buildings2",
                    base = "builder",
                    level = 1
                )
            )
        )

        val progress = VillageProgressAnalytics.calculate(
            village,
            "builder",
            mapOf(
                homeId to entry(homeId, base = "home"),
                builderId to entry(builderId, base = "builder", maxLevel = 2)
            ),
            nowSeconds = 1_000L
        )

        assertEquals(1, progress.trackedCopies)
        assertEquals(0, progress.maxedCopies)
        assertEquals(100, progress.remainingCopies * 100 / progress.trackedCopies)
    }
}
