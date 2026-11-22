package com.huyhoa.coclio

import android.app.Application

/**
 * Keeps the application entry point stable while COC-LIO uses its Cloudflare API backend.
 */
class CocLioApplication : Application() {
    override fun onCreate() {
        super.onCreate()
    }
}
