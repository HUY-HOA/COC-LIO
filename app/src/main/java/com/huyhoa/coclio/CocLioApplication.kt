package com.huyhoa.coclio

import android.app.Activity
import android.app.Application
import android.os.Bundle
import android.os.Handler
import android.os.Looper

class CocLioApplication : Application() {
    private var updateCheckScheduled = false
    private val handler = Handler(Looper.getMainLooper())

    override fun onCreate() {
        super.onCreate()
        registerActivityLifecycleCallbacks(object : ActivityLifecycleCallbacks {
            override fun onActivityCreated(activity: Activity, state: Bundle?) = Unit
            override fun onActivityStarted(activity: Activity) = Unit
            override fun onActivityResumed(activity: Activity) {
                if (activity !is MainActivity) return
                AppUpdateManager.resume(activity)
                if (!updateCheckScheduled) {
                    updateCheckScheduled = true
                    handler.postDelayed({
                        if (!activity.isFinishing && !activity.isDestroyed) AppUpdateManager.check(activity)
                    }, 2_500L)
                }
            }
            override fun onActivityPaused(activity: Activity) = Unit
            override fun onActivityStopped(activity: Activity) = Unit
            override fun onActivitySaveInstanceState(activity: Activity, outState: Bundle) = Unit
            override fun onActivityDestroyed(activity: Activity) = Unit
        })
    }
}
