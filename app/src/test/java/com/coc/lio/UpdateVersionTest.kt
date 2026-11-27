package com.coc.lio

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class UpdateVersionTest {
    @Test
    fun acceptsOnlyNumericVersionComponentsUsedByTheUpdateWorker() {
        assertTrue(UpdateVersion.isValid("1.2"))
        assertTrue(UpdateVersion.isValid("1.2.3"))
        assertTrue(UpdateVersion.isValid("1.2.3.4"))

        assertFalse(UpdateVersion.isValid(""))
        assertFalse(UpdateVersion.isValid("1"))
        assertFalse(UpdateVersion.isValid("1..2"))
        assertFalse(UpdateVersion.isValid("1.2.3-beta"))
        assertFalse(UpdateVersion.isValid("v1.2.3"))
        assertFalse(UpdateVersion.isValid("01.2.3"))
        assertFalse(UpdateVersion.isValid("1.2.3.4.5"))
        assertFalse(UpdateVersion.isValid("1.9007199254740992.3"))
    }

    @Test
    fun comparesNumericComponentsWithoutLexicographicOrSuffixConfusion() {
        assertTrue(UpdateVersion.isNewer("1.9.9", "1.10.0"))
        assertTrue(UpdateVersion.isNewer("1.2", "1.2.1"))
        assertFalse(UpdateVersion.isNewer("1.2.0", "1.2"))
        assertFalse(UpdateVersion.isNewer("2.0.0", "2.0.0-beta1"))
        assertFalse(UpdateVersion.isNewer("invalid", "2.0.0"))
        assertFalse(UpdateVersion.isNewer("1.0.0", "2.0.0-beta1"))
    }

    @Test
    fun releaseTagMustResolveToTheExactPublishedVersion() {
        assertTrue(UpdateVersion.tagMatchesVersion("v1.2.3", "1.2.3"))
        assertTrue(UpdateVersion.tagMatchesVersion("1.2.3", "1.2.3"))
        assertFalse(UpdateVersion.tagMatchesVersion("v1.2.4", "1.2.3"))
        assertFalse(UpdateVersion.tagMatchesVersion("v1.2.3-beta", "1.2.3"))
        assertFalse(UpdateVersion.tagMatchesVersion("../1.2.3", "1.2.3"))
    }
}
