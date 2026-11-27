package com.coc.lio

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class AndroidUpdaterApiPolicyTest {
    @Test
    fun installSourcePermissionGateStartsAtAndroidOreo() {
        assertFalse(AndroidUpdaterApiPolicy.requiresInstallSourceConsent(24))
        assertFalse(AndroidUpdaterApiPolicy.requiresInstallSourceConsent(25))
        assertTrue(AndroidUpdaterApiPolicy.requiresInstallSourceConsent(26))
        assertTrue(AndroidUpdaterApiPolicy.requiresInstallSourceConsent(35))
    }

    @Test
    fun sessionInfoAndNotificationChannelApisAreGuardedFromOreo() {
        assertFalse(AndroidUpdaterApiPolicy.supportsSessionInfoSealed(25))
        assertTrue(AndroidUpdaterApiPolicy.supportsSessionInfoSealed(26))
        assertFalse(AndroidUpdaterApiPolicy.supportsNotificationChannels(25))
        assertTrue(AndroidUpdaterApiPolicy.supportsNotificationChannels(26))
    }

    @Test
    fun requireUserActionAndMutablePendingIntentAreGuardedFromAndroidS() {
        assertFalse(AndroidUpdaterApiPolicy.supportsRequireUserAction(30))
        assertTrue(AndroidUpdaterApiPolicy.supportsRequireUserAction(31))
        assertFalse(AndroidUpdaterApiPolicy.supportsMutablePendingIntent(30))
        assertTrue(AndroidUpdaterApiPolicy.supportsMutablePendingIntent(31))
    }

    @Test
    fun notificationRuntimePermissionAndTypedParcelableStartAtAndroid13() {
        assertFalse(AndroidUpdaterApiPolicy.requiresRuntimeNotificationConsent(32))
        assertTrue(AndroidUpdaterApiPolicy.requiresRuntimeNotificationConsent(33))
        assertFalse(AndroidUpdaterApiPolicy.supportsTypedParcelable(32))
        assertTrue(AndroidUpdaterApiPolicy.supportsTypedParcelable(33))
    }

    @Test
    fun androidNoUserActionTargetSdkThresholdsMatchPackageInstallerContract() {
        assertNull(AndroidUpdaterApiPolicy.minimumTargetForNoUserAction(30))
        assertEquals(29, AndroidUpdaterApiPolicy.minimumTargetForNoUserAction(31))
        assertEquals(29, AndroidUpdaterApiPolicy.minimumTargetForNoUserAction(32))
        assertEquals(30, AndroidUpdaterApiPolicy.minimumTargetForNoUserAction(33))
        assertEquals(31, AndroidUpdaterApiPolicy.minimumTargetForNoUserAction(34))
        assertEquals(33, AndroidUpdaterApiPolicy.minimumTargetForNoUserAction(35))
        assertEquals(34, AndroidUpdaterApiPolicy.minimumTargetForNoUserAction(36))
        assertEquals(35, AndroidUpdaterApiPolicy.minimumTargetForNoUserAction(37))
        assertNull(AndroidUpdaterApiPolicy.minimumTargetForNoUserAction(38))
    }


    @Test
    fun noUserActionRequiresEveryPackageInstallerEligibilityCondition() {
        val eligible = AndroidUpdaterApiPolicy.canRequestNoUserAction(
            osSdkInt = 35,
            appTargetSdk = 35,
            isUpdatingSelf = true,
            hasRequestInstallPackagesPermission = true,
            hasUpdatePackagesWithoutUserActionPermission = true
        )
        assertTrue(eligible)

        assertFalse(
            AndroidUpdaterApiPolicy.canRequestNoUserAction(
                osSdkInt = 35,
                appTargetSdk = 32,
                isUpdatingSelf = true,
                hasRequestInstallPackagesPermission = true,
                hasUpdatePackagesWithoutUserActionPermission = true
            )
        )
        assertFalse(
            AndroidUpdaterApiPolicy.canRequestNoUserAction(
                osSdkInt = 35,
                appTargetSdk = 35,
                isUpdatingSelf = false,
                hasRequestInstallPackagesPermission = true,
                hasUpdatePackagesWithoutUserActionPermission = true
            )
        )
        assertFalse(
            AndroidUpdaterApiPolicy.canRequestNoUserAction(
                osSdkInt = 35,
                appTargetSdk = 35,
                isUpdatingSelf = true,
                hasRequestInstallPackagesPermission = false,
                hasUpdatePackagesWithoutUserActionPermission = true
            )
        )
        assertFalse(
            AndroidUpdaterApiPolicy.canRequestNoUserAction(
                osSdkInt = 35,
                appTargetSdk = 35,
                isUpdatingSelf = true,
                hasRequestInstallPackagesPermission = true,
                hasUpdatePackagesWithoutUserActionPermission = false
            )
        )
        assertFalse(
            AndroidUpdaterApiPolicy.canRequestNoUserAction(
                osSdkInt = 30,
                appTargetSdk = 35,
                isUpdatingSelf = true,
                hasRequestInstallPackagesPermission = true,
                hasUpdatePackagesWithoutUserActionPermission = true
            )
        )
    }

    @Test
    fun configuredTargetSdk35MeetsCurrentAndroid35SelfUpdateThreshold() {
        val targetSdk = 35
        val android15Minimum = AndroidUpdaterApiPolicy.minimumTargetForNoUserAction(35)
        assertTrue(android15Minimum != null && targetSdk >= android15Minimum)
    }
}
