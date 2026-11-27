package com.coc.lio

/**
 * Chooses which persisted updater state must be restored when the app returns
 * to the foreground. Confirmation always takes priority over a stale download.
 */
internal enum class InstallResumeAction {
    SHOW_INSTALL_CONFIRMATION,
    POLL_DOWNLOAD,
    RESUME_PENDING_DOWNLOAD,
    NONE
}

internal object InstallResumePolicy {
    fun decide(
        hasInstallConfirmation: Boolean,
        downloadId: Long,
        pendingUrl: String?
    ): InstallResumeAction = when {
        hasInstallConfirmation -> InstallResumeAction.SHOW_INSTALL_CONFIRMATION
        downloadId > 0L -> InstallResumeAction.POLL_DOWNLOAD
        !pendingUrl.isNullOrBlank() -> InstallResumeAction.RESUME_PENDING_DOWNLOAD
        else -> InstallResumeAction.NONE
    }
}
