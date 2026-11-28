package com.coc.lio

import com.coc.lio.BuildConfig
import android.content.Context
import android.net.Uri
import android.os.Build
import android.util.Base64
import org.json.JSONArray
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL
import java.security.KeyStore
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

internal data class CocCloudUser(
    val id: String,
    val email: String,
    val displayName: String,
    val preferredName: String,
    val role: String,
    val emailVerified: Boolean,
    val requiredConsentVersion: Long
)

internal data class CocGoogleChallenge(
    val challengeId: String,
    val nonce: String
)

internal data class CocRemoteTrackedTarget(
    val id: String,
    val targetType: String,
    val tag: String,
    val name: String,
    val createdAt: Long,
    val lastCheckedAt: Long,
    val nextCheckAt: Long
)

internal object CocCloudSessionStore {
    private const val PREFS = "coc_lio_cloud_session"
    private const val KEY_ALIAS = "coc_lio_api_session_key"
    private const val PROFILE_AAD = "COC-LIO|cloud-profile|v1"
    @Volatile private var roleCache: String? = null

    private fun prefs(context: Context) =
        context.applicationContext.getSharedPreferences(PREFS, Context.MODE_PRIVATE)

    private fun secretKey(): SecretKey {
        val keyStore = KeyStore.getInstance("AndroidKeyStore").apply { load(null) }
        val existing = keyStore.getKey(KEY_ALIAS, null)
        if (existing is SecretKey) return existing

        val generator = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore")
        val spec = KeyGenParameterSpec.Builder(
            KEY_ALIAS,
            KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT
        )
            .setKeySize(256)
            .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
            .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
            .setRandomizedEncryptionRequired(true)
            .build()
        generator.init(spec)
        return generator.generateKey()
    }

    fun save(context: Context, token: String, user: CocCloudUser) {
        val cipher = Cipher.getInstance("AES/GCM/NoPadding")
        cipher.init(Cipher.ENCRYPT_MODE, secretKey())
        val encrypted = cipher.doFinal(token.toByteArray(Charsets.UTF_8))
        prefs(context).edit()
            .putString("token_iv", Base64.encodeToString(cipher.iv, Base64.NO_WRAP))
            .putString("token_value", Base64.encodeToString(encrypted, Base64.NO_WRAP))
            .apply()
        writeEncryptedProfile(
            context,
            JSONObject()
                .put("user_id", user.id)
                .put("email", user.email)
                .put("display_name", user.displayName)
                .put("preferred_name", user.preferredName)
                .put("role", user.role)
                .put("consent_version", user.requiredConsentVersion)
        )
        roleCache = user.role
        CocNotificationSyncScheduler.schedule(context)
        CocFcmRegistration.registerStoredToken(context)
    }

    private fun writeEncryptedProfile(context: Context, profile: JSONObject) {
        val cipher = Cipher.getInstance("AES/GCM/NoPadding")
        cipher.init(Cipher.ENCRYPT_MODE, secretKey())
        cipher.updateAAD(PROFILE_AAD.toByteArray(Charsets.UTF_8))
        val encrypted = cipher.doFinal(profile.toString().toByteArray(Charsets.UTF_8))
        prefs(context).edit()
            .putString("profile_iv", Base64.encodeToString(cipher.iv, Base64.NO_WRAP))
            .putString("profile_value", Base64.encodeToString(encrypted, Base64.NO_WRAP))
            .remove("user_id")
            .remove("email")
            .remove("display_name")
            .remove("preferred_name")
            .remove("role")
            .remove("consent_version")
            .apply()
    }

    private fun cachedProfile(context: Context): JSONObject? {
        val stored = prefs(context)
        val ivText = stored.getString("profile_iv", null)
        val valueText = stored.getString("profile_value", null)
        if (ivText != null || valueText != null) {
            if (ivText.isNullOrBlank() || valueText.isNullOrBlank()) {
                clear(context)
                return null
            }
            return runCatching {
                val cipher = Cipher.getInstance("AES/GCM/NoPadding")
                cipher.init(
                    Cipher.DECRYPT_MODE,
                    secretKey(),
                    GCMParameterSpec(128, Base64.decode(ivText, Base64.NO_WRAP))
                )
                cipher.updateAAD(PROFILE_AAD.toByteArray(Charsets.UTF_8))
                JSONObject(cipher.doFinal(Base64.decode(valueText, Base64.NO_WRAP)).toString(Charsets.UTF_8))
            }.getOrElse {
                clear(context)
                null
            }
        }

        val legacyEmail = stored.getString("email", null)
        val legacyId = stored.getString("user_id", null)
        if (legacyEmail.isNullOrBlank() && legacyId.isNullOrBlank()) return null
        val profile = JSONObject()
            .put("user_id", legacyId.orEmpty())
            .put("email", legacyEmail.orEmpty())
            .put("display_name", stored.getString("display_name", "").orEmpty())
            .put("preferred_name", stored.getString("preferred_name", "").orEmpty())
            .put("role", stored.getString("role", "").orEmpty())
            .put("consent_version", stored.getLong("consent_version", 0L))
        writeEncryptedProfile(context, profile)
        return profile
    }

    fun accessToken(context: Context): String? {
        val stored = prefs(context)
        val ivText = stored.getString("token_iv", null) ?: return null
        val valueText = stored.getString("token_value", null) ?: return null
        return runCatching {
            val cipher = Cipher.getInstance("AES/GCM/NoPadding")
            val iv = Base64.decode(ivText, Base64.NO_WRAP)
            val encrypted = Base64.decode(valueText, Base64.NO_WRAP)
            cipher.init(Cipher.DECRYPT_MODE, secretKey(), GCMParameterSpec(128, iv))
            String(cipher.doFinal(encrypted), Charsets.UTF_8)
        }.getOrElse {
            clear(context)
            null
        }
    }

    fun cachedEmail(context: Context): String? =
        cachedProfile(context)?.optString("email")?.takeIf { it.isNotBlank() }

    fun cachedUserId(context: Context): String? =
        cachedProfile(context)?.optString("user_id")?.takeIf { it.isNotBlank() }

    fun cachedConsentVersion(context: Context): Long =
        cachedProfile(context)?.optLong("consent_version", 0L) ?: 0L

    fun cachedRole(context: Context): String? =
        cachedProfile(context)?.optString("role")?.takeIf { it.isNotBlank() }?.also { roleCache = it }

    fun isCurrentOwner(): Boolean = roleCache == "OWNER"

    fun clear(context: Context) {
        CocNotificationSyncScheduler.cancel(context)
        CocClanTrackingScheduler.cancel(context)
        prefs(context).edit().clear().apply()
        roleCache = null
    }
}

internal object CocCloudApi {
    private const val BASE_URL = BuildConfig.COC_API_BASE_URL
    private const val CONNECT_TIMEOUT_MS = 15000
    private const val READ_TIMEOUT_MS = 20000

    private suspend fun request(
        context: Context,
        path: String,
        method: String,
        body: JSONObject? = null,
        authenticated: Boolean = false
    ): JSONObject = withContext(Dispatchers.IO) {
        require(BASE_URL.startsWith("https://")) {
            "Địa chỉ máy chủ COC-LIO chưa được cấu hình HTTPS."
        }
        val connection = (URL(BASE_URL.trimEnd('/') + path).openConnection() as HttpURLConnection).apply {
            requestMethod = method
            instanceFollowRedirects = false
            connectTimeout = CONNECT_TIMEOUT_MS
            readTimeout = READ_TIMEOUT_MS
            setRequestProperty("Accept", "application/json")
            setRequestProperty("User-Agent", "COC-LIO-Android/" + BuildConfig.VERSION_NAME)
            if (body != null) {
                doOutput = true
                setRequestProperty("Content-Type", "application/json; charset=utf-8")
            }
            if (authenticated) {
                val token = CocCloudSessionStore.accessToken(context)
                    ?: throw IllegalStateException("Phiên đăng nhập đã hết hạn. Vui lòng đăng nhập lại.")
                setRequestProperty("Authorization", "Bearer " + token)
            }
        }
        try {
            if (body != null) {
                connection.outputStream.use { output ->
                    output.write(body.toString().toByteArray(Charsets.UTF_8))
                }
            }
            val status = connection.responseCode
            val stream = if (status in 200..299) connection.inputStream else connection.errorStream
            val responseText = stream?.bufferedReader(Charsets.UTF_8)?.use { it.readText() }.orEmpty()
            val response = if (responseText.isBlank()) JSONObject() else JSONObject(responseText)
            if (status !in 200..299) {
                val message = response.optString("message").ifBlank {
                    "Máy chủ COC-LIO trả về lỗi HTTP " + status + "."
                }
                throw IllegalStateException(message)
            }
            response
        } finally {
            connection.disconnect()
        }
    }

    private fun parseUser(json: JSONObject): CocCloudUser =
        CocCloudUser(
            id = json.optString("id"),
            email = json.optString("email"),
            displayName = json.optString("displayName"),
            preferredName = json.optString("preferredName"),
            role = json.optString("role", "CUSTOMER"),
            emailVerified = json.optBoolean("emailVerified", false),
            requiredConsentVersion = json.optLong("requiredAccountDataConsentVersion", 0L)
        )

    suspend fun createChallenge(context: Context): CocGoogleChallenge {
        val json = request(context, "/api/auth/challenge", "POST", JSONObject())
        return CocGoogleChallenge(
            challengeId = json.optString("challengeId"),
            nonce = json.optString("nonce")
        ).also {
            check(it.challengeId.isNotBlank() && it.nonce.isNotBlank()) {
                "Máy chủ không tạo được yêu cầu đăng nhập."
            }
        }
    }

    suspend fun authenticate(
        context: Context,
        idToken: String,
        challenge: CocGoogleChallenge,
        expectedEmail: String,
        deviceInfo: Map<String, Any>
    ): CocCloudUser {
        val body = JSONObject().apply {
            put("idToken", idToken)
            put("challengeId", challenge.challengeId)
            put("nonce", challenge.nonce)
            put("deviceLabel", listOf(Build.MANUFACTURER, Build.MODEL).filter { it.isNotBlank() }.joinToString(" ").take(100))
            put("deviceInfo", JSONObject(deviceInfo))
        }
        val json = request(context, "/api/auth/google", "POST", body)
        val token = json.optString("accessToken")
        val userJson = json.optJSONObject("user")
            ?: throw IllegalStateException("Máy chủ không trả về hồ sơ tài khoản.")
        val user = parseUser(userJson)
        if (token.isBlank() || !user.email.equals(expectedEmail, ignoreCase = true)) {
            throw IllegalStateException("Tài khoản Google được xác thực không khớp với tài khoản đã chọn.")
        }
        CocCloudSessionStore.save(context, token, user)
        return user
    }

    suspend fun pingPresence(context: Context) {
        request(
            context,
            "/api/auth/ping",
            "POST",
            JSONObject(),
            authenticated = true
        )
    }

    suspend fun restoreSession(context: Context): CocCloudUser? {
        if (CocCloudSessionStore.accessToken(context).isNullOrBlank()) return null
        return try {
            val json = request(context, "/api/auth/me", "GET", authenticated = true)
            val userJson = json.optJSONObject("user")
                ?: throw IllegalStateException("Máy chủ không trả về hồ sơ tài khoản.")
            parseUser(userJson).also { user ->
                val token = CocCloudSessionStore.accessToken(context)
                    ?: throw IllegalStateException("Phiên đăng nhập không còn hợp lệ.")
                CocCloudSessionStore.save(context, token, user)
            }
        } catch (error: Exception) {
            val message = error.message.orEmpty()
            if (message.contains("hết hạn", ignoreCase = true) ||
                message.contains("đăng nhập", ignoreCase = true) ||
                message.contains("401", ignoreCase = true) ||
                message.contains("403", ignoreCase = true)
            ) {
                CocCloudSessionStore.clear(context)
                null
            } else {
                throw error
            }
        }
    }

    suspend fun saveConsent(context: Context, version: Long) {
        request(
            context,
            "/api/account/consent",
            "POST",
            JSONObject().put("version", version),
            authenticated = true
        )
        val restored = restoreSession(context)
        if (restored == null) throw IllegalStateException("Không thể xác nhận phiên đăng nhập sau khi lưu đồng ý.")
        CocFcmRegistration.registerStoredToken(context)
    }

    suspend fun savePreferredName(context: Context, name: String) {
        request(
            context,
            "/api/account/profile",
            "POST",
            JSONObject().put("preferredName", name.trim()),
            authenticated = true
        )
    }

    suspend fun loadAdminAccounts(context: Context): List<AdminGoogleAccount> {
        val json = request(context, "/api/admin/accounts", "GET", authenticated = true)
        val array = json.optJSONArray("accounts") ?: JSONArray()
        return buildList {
            for (index in 0 until array.length()) {
                val item = array.optJSONObject(index) ?: continue
                add(
                    AdminGoogleAccount(
                        uid = item.optString("uid"),
                        email = item.optString("email"),
                        preferredName = item.optString("preferredName"),
                        displayName = item.optString("displayName"),
                        givenName = item.optString("givenName"),
                        familyName = item.optString("familyName"),
                        photoUrl = item.optString("photoUrl"),
                        emailVerified = item.optBoolean("emailVerified"),
                        providerId = item.optString("providerId", "google.com"),
                        signInCount = item.optLong("signInCount"),
                        createdAt = item.optLong("createdAt"),
                        lastSignInAt = item.optLong("lastSignInAt"),
                        updatedAt = item.optLong("updatedAt"),
                        isAdmin = item.optBoolean("isAdmin"),
                        isOnline = item.optBoolean("isOnline"),
                        firstOpenedAt = item.optLong("firstOpenedAt"),
                        lastOpenedAt = item.optLong("lastOpenedAt"),
                        appOpenCount = item.optLong("appOpenCount"),
                        deviceManufacturer = item.optString("deviceManufacturer"),
                        deviceModel = item.optString("deviceModel"),
                        deviceBrand = item.optString("deviceBrand"),
                        deviceProduct = item.optString("deviceProduct"),
                        deviceCodeName = item.optString("deviceCodeName"),
                        supportedAbis = item.optString("supportedAbis"),
                        localeTag = item.optString("localeTag"),
                        timeZoneId = item.optString("timeZoneId"),
                        screenWidthPx = item.optLong("screenWidthPx"),
                        screenHeightPx = item.optLong("screenHeightPx"),
                        densityDpi = item.optLong("densityDpi"),
                        networkType = item.optString("networkType"),
                        networkStatus = item.optString("networkStatus"),
                        networkValidated = item.optBoolean("networkValidated"),
                        androidVersion = item.optString("androidVersion"),
                        sdkInt = item.optLong("sdkInt"),
                        appVersionName = item.optString("appVersionName"),
                        appVersionCode = item.optLong("appVersionCode"),
                        accountDisabled = item.optBoolean("accountDisabled")
                    )
                )
            }
        }.sortedWith(compareByDescending<AdminGoogleAccount> { it.isAdmin }.thenByDescending { it.lastSignInAt })
    }

    suspend fun setAccountDisabled(context: Context, uid: String, disabled: Boolean) {
        require(uid.isNotBlank()) { "Thiếu mã tài khoản cần cập nhật." }
        request(
            context,
            "/api/admin/accounts/" + Uri.encode(uid) + "/status",
            "POST",
            JSONObject().put("accountDisabled", disabled),
            authenticated = true
        )
    }

    suspend fun deleteAccountProfile(context: Context, uid: String) {
        require(uid.isNotBlank()) { "Thiếu mã tài khoản cần xóa." }
        request(
            context,
            "/api/admin/accounts/" + Uri.encode(uid) + "/delete",
            "POST",
            authenticated = true
        )
    }

    suspend fun signOut(context: Context) {
        runCatching { CocFcmRegistration.unregisterCurrentDevice(context) }
        if (!CocCloudSessionStore.accessToken(context).isNullOrBlank()) {
            runCatching {
                request(context, "/api/auth/logout", "POST", JSONObject(), authenticated = true)
            }
        }
        CocCloudSessionStore.clear(context)
    }


    suspend fun registerPushDevice(context: Context, token: String) {
        if (token.isBlank()) return
        request(
            context,
            "/api/push/devices",
            "POST",
            JSONObject()
                .put("token", token)
                .put("deviceLabel", listOf(Build.MANUFACTURER, Build.MODEL).filter { it.isNotBlank() }.joinToString(" ").take(100)),
            authenticated = true
        )
    }

    suspend fun unregisterPushDevice(context: Context, token: String) {
        if (token.isBlank()) return
        request(
            context,
            "/api/push/devices",
            "DELETE",
            JSONObject().put("token", token),
            authenticated = true
        )
    }

    private fun parseTrackedTargets(array: JSONArray): List<CocRemoteTrackedTarget> =
        buildList {
            for (index in 0 until array.length()) {
                val item = array.optJSONObject(index) ?: continue
                val id = item.optString("id")
                if (id.isBlank()) continue
                add(
                    CocRemoteTrackedTarget(
                        id = id,
                        targetType = item.optString("targetType", "player"),
                        tag = item.optString("tag"),
                        name = item.optString("name").ifBlank { item.optString("tag") },
                        createdAt = item.optLong("createdAt") * 1000L,
                        lastCheckedAt = item.optLong("lastCheckedAt") * 1000L,
                        nextCheckAt = item.optLong("nextCheckAt") * 1000L
                    )
                )
            }
        }

    suspend fun listTrackedTargets(context: Context): List<CocRemoteTrackedTarget> {
        val response = request(context, "/api/tracking/targets", "GET", authenticated = true)
        var current = parseTrackedTargets(response.optJSONArray("targets") ?: JSONArray())

        // Migrate legacy device-only Clan entries, even when other remote targets already exist.
        val remoteKeys = current.map { it.targetType + ":" + it.tag.uppercase() }.toMutableSet()
        for (legacy in CocTrackedClanStore.list(context).take(10)) {
            val key = "clan:" + legacy.tag.uppercase()
            if (key in remoteKeys) {
                CocTrackedClanStore.remove(context, legacy.tag)
                continue
            }
            val migrated = runCatching { addTrackedTarget(context, "clan", legacy.tag) }.isSuccess
            if (migrated) {
                CocTrackedClanStore.remove(context, legacy.tag)
                remoteKeys.add(key)
            }
        }
        if (remoteKeys.isNotEmpty()) {
            current = parseTrackedTargets(
                request(context, "/api/tracking/targets", "GET", authenticated = true)
                    .optJSONArray("targets") ?: JSONArray()
            )
        }
        return current
    }

    suspend fun addTrackedTarget(context: Context, targetType: String, tag: String): CocRemoteTrackedTarget {
        val response = request(
            context,
            "/api/tracking/targets",
            "POST",
            JSONObject().put("targetType", targetType).put("tag", tag),
            authenticated = true
        )
        val item = response.optJSONObject("target")
            ?: throw IllegalStateException("Máy chủ không trả về hồ sơ theo dõi.")
        return CocRemoteTrackedTarget(
            id = item.optString("id"),
            targetType = item.optString("targetType"),
            tag = item.optString("tag"),
            name = item.optString("name").ifBlank { item.optString("tag") },
            createdAt = item.optLong("createdAt") * 1000L,
            lastCheckedAt = item.optLong("lastCheckedAt") * 1000L,
            nextCheckAt = item.optLong("nextCheckAt") * 1000L
        )
    }

    suspend fun removeTrackedTarget(context: Context, id: String) {
        request(context, "/api/tracking/targets/" + Uri.encode(id), "DELETE", authenticated = true)
    }

    suspend fun checkTrackedTarget(context: Context, id: String): List<String> {
        val response = request(
            context,
            "/api/tracking/targets/" + Uri.encode(id) + "/check",
            "POST",
            JSONObject(),
            authenticated = true
        )
        val changes = response.optJSONArray("changes") ?: JSONArray()
        return buildList { for (index in 0 until changes.length()) add(changes.optString(index)) }
    }

    suspend fun markNotificationRead(context: Context, id: String) {
        if (id.isBlank()) return
        request(
            context,
            "/api/notifications/" + Uri.encode(id) + "/read",
            "POST",
            JSONObject(),
            authenticated = true
        )
    }

    suspend fun syncNotifications(context: Context) {
        val response = request(context, "/api/notifications", "GET", authenticated = true)
        val notifications = response.optJSONArray("notifications") ?: JSONArray()
        for (index in 0 until notifications.length()) {
            val item = notifications.optJSONObject(index) ?: continue
            val id = item.optString("id").takeIf { it.isNotBlank() } ?: continue
            val displayed = CocLocalNotificationCenter.show(
                context,
                id,
                item.optString("title", "COC-LIO"),
                item.optString("body")
            )
            if (displayed) {
                request(
                    context,
                    "/api/notifications/" + Uri.encode(id) + "/read",
                    "POST",
                    JSONObject(),
                    authenticated = true
                )
            }
        }
    }

    fun cachedEmail(context: Context): String? = CocCloudSessionStore.cachedEmail(context)
    fun cachedUserId(context: Context): String? = CocCloudSessionStore.cachedUserId(context)
    fun isCurrentOwner(): Boolean = CocCloudSessionStore.isCurrentOwner()
}
