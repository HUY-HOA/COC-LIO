package com.coc.lio

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class CocLioReleaseCheckerTest {
    @Test
    fun recognizesNewerStableRelease() {
        assertEquals(true, CocLioReleaseChecker.isNewerVersion("1.0.3", "1.0.2"))
        assertEquals(true, CocLioReleaseChecker.isNewerVersion("v1.1.0", "1.0.9"))
    }

    @Test
    fun treatsSameOrOlderVersionAsNotNewer() {
        assertEquals(false, CocLioReleaseChecker.isNewerVersion("1.0.2", "1.0.2"))
        assertEquals(false, CocLioReleaseChecker.isNewerVersion("1.0.1", "1.0.2"))
        assertEquals(false, CocLioReleaseChecker.isNewerVersion("1.2", "1.2.0"))
    }

    @Test
    fun rejectsMalformedVersionStrings() {
        assertNull(CocLioReleaseChecker.isNewerVersion("latest", "1.0.2"))
        assertNull(CocLioReleaseChecker.isNewerVersion("1.0.3-beta", "1.0.2"))
        assertNull(CocLioReleaseChecker.isNewerVersion("1.0.3", ""))
        assertNull(CocLioReleaseChecker.isNewerVersion("1.0.3.4.5", "1.0.2"))
    }
}
