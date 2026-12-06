package com.coc.lio

import android.app.Activity
import android.app.Application
import android.os.Bundle
import coil.imageLoader
import java.io.File
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch

class CocLioApplication : Application() {
    private val migrationScope = CoroutineScope(SupervisorJob() + Dispatchers.IO)

    private fun clearLegacyGameArtworkCachesOnce() {
        val preferences = getSharedPreferences("coc_lio_migrations", MODE_PRIVATE)
        if (preferences.getBoolean("legacy_community_artwork_cache_removed_v1", false)) return

        migrationScope.launch {
            runCatching { File(filesDir, "coc-lio-assets").deleteRecursively() }
            runCatching { File(cacheDir, "coc-widget-icons").deleteRecursively() }
            runCatching { applicationContext.imageLoader.diskCache?.clear() }

            preferences.edit()
                .putBoolean("legacy_community_artwork_cache_removed_v1", true)
                .apply()
        }
    }
    override fun onCreate() {
        super.onCreate()
        clearLegacyGameArtworkCachesOnce()
        registerActivityLifecycleCallbacks(object : ActivityLifecycleCallbacks {
            override fun onActivityCreated(activity: Activity, state: Bundle?) = Unit
            override fun onActivityStarted(activity: Activity) = Unit
            override fun onActivityResumed(activity: Activity) {
                if (activity !is MainActivity) return
                // Only notification synchronization runs here; APK updates are manual via GitHub Releases.
                if (!CocCloudSessionStore.accessToken(activity).isNullOrBlank()) {
                    CocNotificationSyncScheduler.schedule(activity)
                }
            }
            override fun onActivityPaused(activity: Activity) = Unit
            override fun onActivityStopped(activity: Activity) = Unit
            override fun onActivitySaveInstanceState(activity: Activity, outState: Bundle) = Unit
            override fun onActivityDestroyed(activity: Activity) = Unit
        })
    }
}
