package com.coc.lio

import android.os.Build
import androidx.annotation.ChecksSdkIntAtLeast

/**
 * Centralized Android API gates used by the updater.
 *
 * Keep these boundaries explicit so older supported Android versions never
 * execute APIs introduced in newer platform releases.
 */
internal object AndroidUpdaterApiPolicy {
    /** Runtime SDK gate understood by Android Lint. */
    @ChecksSdkIntAtLeast(parameter = 0)
    fun isRuntimeAtLeast(apiLevel: Int): Boolean = Build.VERSION.SDK_INT >= apiLevel

    fun supportsSessionInfoSealed(sdkInt: Int): Boolean = sdkInt >= 26
    fun requiresInstallSourceConsent(sdkInt: Int): Boolean = sdkInt >= 26
    fun supportsNotificationChannels(sdkInt: Int): Boolean = sdkInt >= 26
    fun supportsRequireUserAction(sdkInt: Int): Boolean = sdkInt >= 31
    fun supportsMutablePendingIntent(sdkInt: Int): Boolean = sdkInt >= 31
    fun requiresRuntimeNotificationConsent(sdkInt: Int): Boolean = sdkInt >= 33
    fun supportsTypedParcelable(sdkInt: Int): Boolean = sdkInt >= 33

    /**
     * Minimum target SDK Android requires from an installer to honor
     * USER_ACTION_NOT_REQUIRED for self-updates / eligible updates.
     *
     * Values follow the PackageInstaller.SessionParams API contract.
     * The updater must still handle STATUS_PENDING_USER_ACTION.
     */
    fun minimumTargetForNoUserAction(osSdkInt: Int): Int? = when {
        osSdkInt in 31..32 -> 29
        osSdkInt == 33 -> 30
        osSdkInt == 34 -> 31
        osSdkInt == 35 -> 33
        osSdkInt == 36 -> 34
        osSdkInt == 37 -> 35
        else -> null
    }

    fun canRequestNoUserAction(
        osSdkInt: Int,
        appTargetSdk: Int,
        isUpdatingSelf: Boolean,
        hasRequestInstallPackagesPermission: Boolean,
        hasUpdatePackagesWithoutUserActionPermission: Boolean
    ): Boolean {
        val minimumTarget = minimumTargetForNoUserAction(osSdkInt) ?: return false
        return appTargetSdk >= minimumTarget &&
            isUpdatingSelf &&
            hasRequestInstallPackagesPermission &&
            hasUpdatePackagesWithoutUserActionPermission
    }
}
