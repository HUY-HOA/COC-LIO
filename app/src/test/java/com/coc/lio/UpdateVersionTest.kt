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
    fun fullApkUrlMustMatchTheExactHttpsReleaseRoute() {
        val host = "coc-lio-updates.coc-lio-huyhoahaikba.workers.dev"
        val valid = "https://$host/v1/download/v1.2.3"
        assertTrue(UpdateVersion.isValidFullApkDownloadUrl(valid, host, "1.2.3", "v1.2.3"))

        listOf(
            "http://$host/v1/download/v1.2.3",
            "https://$host.evil.test/v1/download/v1.2.3",
            "https://user@$host/v1/download/v1.2.3",
            "https://$host:443/v1/download/v1.2.3",
            "$valid?redirect=1",
            "$valid#fragment",
            "$valid/extra",
            "https://$host/v1/download/v1.2.4"
        ).forEach { url ->
            assertFalse("Must reject $url", UpdateVersion.isValidFullApkDownloadUrl(url, host, "1.2.3", "v1.2.3"))
        }
    }

    @Test
    fun deltaUrlMustMatchTheExactTagAndSingleBaseVersionQuery() {
        val host = "coc-lio-updates.coc-lio-huyhoahaikba.workers.dev"
        val valid = "https://$host/v1/delta-download/v1.2.3?from=1.2.2"
        assertTrue(UpdateVersion.isValidDeltaDownloadUrl(valid, host, "v1.2.3", "1.2.2"))

        listOf(
            "http://$host/v1/delta-download/v1.2.3?from=1.2.2",
            "https://user@$host/v1/delta-download/v1.2.3?from=1.2.2",
            "https://$host:443/v1/delta-download/v1.2.3?from=1.2.2",
            "https://$host/v1/delta-download/v1.2.3?from=1.2.1",
            "$valid&other=1",
            "$valid#fragment",
            "$valid/extra",
            "https://$host/v1/delta-download/v1.2.4?from=1.2.2"
        ).forEach { url ->
            assertFalse("Must reject $url", UpdateVersion.isValidDeltaDownloadUrl(url, host, "v1.2.3", "1.2.2"))
        }
        assertFalse(UpdateVersion.isValidDeltaDownloadUrl(valid, host, "../1.2.3", "1.2.2"))
        assertFalse(UpdateVersion.isValidDeltaDownloadUrl(valid, host, "v1.2.3", "1.2.2-beta"))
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
