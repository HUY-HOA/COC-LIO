package com.coc.lio

import org.junit.Assert.assertEquals
import org.junit.Test

class InstallResumePolicyTest {
    @Test
    fun installConfirmationTakesPriorityOverAStaleDownload() {
        assertEquals(
            InstallResumeAction.SHOW_INSTALL_CONFIRMATION,
            InstallResumePolicy.decide(
                hasInstallConfirmation = true,
                downloadId = 42L,
                pendingUrl = "https://updates.example/v1/download/v1.2.3"
            )
        )
    }

    @Test
    fun existingDownloadIsReattachedAfterTheAppReturns() {
        assertEquals(
            InstallResumeAction.POLL_DOWNLOAD,
            InstallResumePolicy.decide(
                hasInstallConfirmation = false,
                downloadId = 42L,
                pendingUrl = "https://updates.example/v1/download/v1.2.3"
            )
        )
    }

    @Test
    fun pendingDownloadIsStartedWhenPermissionWasGrantedAfterReturning() {
        assertEquals(
            InstallResumeAction.RESUME_PENDING_DOWNLOAD,
            InstallResumePolicy.decide(
                hasInstallConfirmation = false,
                downloadId = -1L,
                pendingUrl = "https://updates.example/v1/download/v1.2.3"
            )
        )
    }

    @Test
    fun emptyUpdaterStateDoesNothing() {
        assertEquals(
            InstallResumeAction.NONE,
            InstallResumePolicy.decide(
                hasInstallConfirmation = false,
                downloadId = -1L,
                pendingUrl = null
            )
        )
    }

    @Test
    fun blankPendingUrlDoesNotStartARequest() {
        assertEquals(
            InstallResumeAction.NONE,
            InstallResumePolicy.decide(
                hasInstallConfirmation = false,
                downloadId = 0L,
                pendingUrl = "   "
            )
        )
    }
}
