package com.huyhoa.coclio.data

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class VillagePlayerComparisonAnalyticsTest {
    private fun snapshot(tag: String, timestamp: Long, name: String? = null) =
        VillageSnapshot(
            tag = tag,
            timestamp = timestamp,
            items = emptyList(),
            extras = emptyMap(),
            rawJson = "{}",
            villageName = name
        )

    @Test
    fun latestSnapshotsKeepsOnlyNewestSnapshotPerPlayerAndSortsNewestFirst() {
        val history = listOf(
            snapshot("#AAA", 100L, "Làng A cũ"),
            snapshot("#BBB", 250L, "Làng B"),
            snapshot("#AAA", 300L, "Làng A mới"),
            snapshot("#CCC", 150L, "Làng C"),
            snapshot("#BBB", 200L, "Làng B cũ")
        )

        val result = VillagePlayerComparisonAnalytics.latestSnapshots(history)

        assertEquals(listOf("#AAA", "#BBB", "#CCC"), result.map { it.tag })
        assertEquals(listOf(300L, 250L, 150L), result.map { it.timestamp })
        assertEquals("Làng A mới", result.first().villageName)
    }

    @Test
    fun compareDoesNotInventProgressWhenSnapshotHasNoBaseItems() {
        val result = VillagePlayerComparisonAnalytics.compare(
            history = listOf(snapshot("#AAA", 100L)),
            catalog = emptyMap(),
            nowSeconds = 100L
        )

        assertEquals(1, result.size)
        assertNull(result.single().homeProgress)
        assertNull(result.single().builderProgress)
        assertEquals(0, result.single().activeUpgradeCount)
    }
}
