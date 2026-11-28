package com.coc.lio

import android.app.Activity
import android.app.Application
import android.os.Bundle

class CocLioApplication : Application() {
    override fun onCreate() {
        super.onCreate()
        CocPushManager.initialize(this)
        CocClanTrackingScheduler.cancel(this)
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
                    CocPushManager.ensureRegistered(activity)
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
