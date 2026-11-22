package com.huyhoa.coclio

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class MainActivityNavigationTest {
    @Test
    fun backFromUpgradesReturnsToJsonWithoutExitConfirmation() {
        assertEquals(2 to 0, previousCocLioNavigationState(selectedTab = 3, jsonSection = 0))
        assertEquals(false, shouldConfirmCocLioExit(selectedTab = 3, jsonSection = 0))
    }

    @Test
    fun backFromSettingsRestoresThePreviouslySelectedJsonSection() {
        assertEquals(2 to 1, previousCocLioNavigationState(selectedTab = 4, jsonSection = 1))
        assertEquals(2 to 0, previousCocLioNavigationState(selectedTab = 4, jsonSection = 0))
    }

    @Test
    fun backFromJsonHistoryReturnsToOverview() {
        assertEquals(2 to 0, previousCocLioNavigationState(selectedTab = 2, jsonSection = 1))
    }

    @Test
    fun backAtRootRequiresExplicitExitConfirmation() {
        assertNull(previousCocLioNavigationState(selectedTab = 2, jsonSection = 0))
        assertEquals(true, shouldConfirmCocLioExit(selectedTab = 2, jsonSection = 0))
    }

    @Test
    fun backFromNestedScreenNavigatesInsteadOfRequestingExitConfirmation() {
        assertEquals(false, shouldConfirmCocLioExit(selectedTab = 4, jsonSection = 1))
        assertEquals(false, shouldConfirmCocLioExit(selectedTab = 3, jsonSection = 0))
        assertEquals(false, shouldConfirmCocLioExit(selectedTab = 2, jsonSection = 1))
    }
}
