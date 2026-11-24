package com.coc.lio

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
                val profile = AccountProfileStore.active(activity)
                if (profile != "local" && AppPreferences.notificationsEnabled(activity, profile)) {
                    FcmPushNotifications.requestPermissionIfNeeded(activity)
                    FcmPushNotifications.initialize(activity)
                }
                AppUpdateManager.resume(activity)
            }
            override fun onActivityPaused(activity: Activity) = Unit
            override fun onActivityStopped(activity: Activity) = Unit
            override fun onActivitySaveInstanceState(activity: Activity, outState: Bundle) = Unit
            override fun onActivityDestroyed(activity: Activity) = Unit
        })
    }
}
