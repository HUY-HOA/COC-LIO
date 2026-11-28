package com.coc.lio

import android.app.Activity
import android.app.Application
import android.os.Bundle
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch

class CocLioApplication : Application() {
    private val applicationScope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    @Volatile private var lastTrackingSyncUser = ""
    @Volatile private var lastTrackingSyncAt = 0L
    @Volatile private var trackingSyncInProgress = false

    override fun onCreate() {
        super.onCreate()
        CocPushRegistrar.initialize(this)
        registerActivityLifecycleCallbacks(object : ActivityLifecycleCallbacks {
            override fun onActivityCreated(activity: Activity, state: Bundle?) = Unit
            override fun onActivityStarted(activity: Activity) = Unit
            override fun onActivityResumed(activity: Activity) {
                if (activity !is MainActivity) return
                AppUpdateManager.onActivityResumed(activity)
                AppUpdateManager.checkOnStartup(activity)
                AppUpdateManager.resume(activity)
                if (!CocCloudSessionStore.accessToken(activity).isNullOrBlank()) {
                    CocNotificationSyncScheduler.schedule(activity)
                    CocPushRegistrar.sync(activity)
                    val userId = CocCloudSessionStore.cachedUserId(activity).orEmpty()
                    val now = System.currentTimeMillis()
                    if (userId.isNotBlank() && !trackingSyncInProgress &&
                        (userId != lastTrackingSyncUser || now - lastTrackingSyncAt > 30 * 60 * 1000L)
                    ) {
                        trackingSyncInProgress = true
                        applicationScope.launch {
                            try {
                                runCatching {
                                    CocCloudApi.syncLocalTrackingTargets(activity.applicationContext)
                                }.onSuccess {
                                    lastTrackingSyncUser = userId
                                    lastTrackingSyncAt = System.currentTimeMillis()
                                }.onFailure { error ->
                                    android.util.Log.w("COC-LIO", "Watchlist sync will retry on next app resume.", error)
                                }
                            } finally {
                                trackingSyncInProgress = false
                            }
                        }
                    }
                }
            }
            override fun onActivityPaused(activity: Activity) {
                if (activity is MainActivity) AppUpdateManager.onActivityPaused(activity)
            }
            override fun onActivityStopped(activity: Activity) = Unit
            override fun onActivitySaveInstanceState(activity: Activity, outState: Bundle) = Unit
            override fun onActivityDestroyed(activity: Activity) = Unit
        })
    }
}
