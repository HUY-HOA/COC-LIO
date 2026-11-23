package com.huyhoa.coclio

import android.app.Activity
import android.app.Application
import android.os.Bundle

class CocLioApplication : Application() {
    override fun onCreate() {
        super.onCreate()
        registerActivityLifecycleCallbacks(object : ActivityLifecycleCallbacks {
            override fun onActivityCreated(activity: Activity, state: Bundle?) = Unit
            override fun onActivityStarted(activity: Activity) = Unit
            override fun onActivityResumed(activity: Activity) {
                if (activity !is MainActivity) return
                AppUpdateManager.resume(activity)
                AppUpdateManager.startAnnouncementPolling(activity)
            }
            override fun onActivityPaused(activity: Activity) {
                if (activity is MainActivity) AppUpdateManager.stopAnnouncementPolling(activity)
            }
            override fun onActivityStopped(activity: Activity) = Unit
            override fun onActivitySaveInstanceState(activity: Activity, outState: Bundle) = Unit
            override fun onActivityDestroyed(activity: Activity) = Unit
        })
    }
}
