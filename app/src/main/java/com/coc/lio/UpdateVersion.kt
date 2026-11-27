package com.coc.lio

/**
 * Shared version rules for the Android updater.
 *
 * Supported versions match the Cloudflare updater: x.y, x.y.z or x.y.z.w,
 * with each numeric component within JavaScript's safe-integer range.
 */

internal object UpdateVersion {
    private const val MAX_SAFE_INTEGER = 9_007_199_254_740_991L
    private val VERSION_PATTERN = Regex("""^(?:0|[1-9]\d*)(?:\.(?:0|[1-9]\d*)){1,3}$""")
    private val TAG_PATTERN = Regex("""^[A-Za-z0-9._-]{1,100}$""")

    private fun parts(value: String): List<Long>? {
        val normalized = value.trim()
        if (!VERSION_PATTERN.matches(normalized)) return null

        val parsed = normalized.split('.').map { part ->
            val number = part.toLongOrNull() ?: return null
            if (number < 0L || number > MAX_SAFE_INTEGER) return null
            number
        }
        return parsed
    }

    fun isValid(value: String): Boolean = parts(value) != null

    fun isNewer(current: String, latest: String): Boolean {
        val currentParts = parts(current) ?: return false
        val latestParts = parts(latest) ?: return false

        for (index in 0 until maxOf(currentParts.size, latestParts.size)) {
            val currentPart = currentParts.getOrElse(index) { 0L }
            val latestPart = latestParts.getOrElse(index) { 0L }
            if (latestPart != currentPart) return latestPart > currentPart
        }
        return false
    }

    fun tagMatchesVersion(tag: String, version: String): Boolean {
        val normalizedTag = tag.trim()
        if (!TAG_PATTERN.matches(normalizedTag)) return false
        val versionFromTag = if (normalizedTag.startsWith("v", ignoreCase = true)) {
            normalizedTag.substring(1)
        } else {
            normalizedTag
        }
        return versionFromTag == version.trim() && isValid(versionFromTag)
    }

    /** Accept only the canonical HTTPS release asset route for the exact published tag. */
    fun isValidFullApkDownloadUrl(
        rawUrl: String,
        expectedHost: String,
        version: String,
        tag: String
    ): Boolean {
        if (!tagMatchesVersion(tag, version)) return false
        val uri = runCatching { java.net.URI(rawUrl) }.getOrNull() ?: return false
        return uri.scheme.equals("https", ignoreCase = true) &&
            uri.host.equals(expectedHost, ignoreCase = true) &&
            uri.rawUserInfo == null &&
            uri.port == -1 &&
            uri.rawQuery == null &&
            uri.rawFragment == null &&
            uri.rawPath == "/v1/download/" + tag
    }

    /** Accept only the exact Delta route and its single, version-bound query parameter. */
    fun isValidDeltaDownloadUrl(
        rawUrl: String,
        expectedHost: String,
        tag: String,
        baseVersion: String
    ): Boolean {
        if (!isValid(baseVersion) || !tagMatchesVersion(tag, versionFromTag(tag))) return false
        val uri = runCatching { java.net.URI(rawUrl) }.getOrNull() ?: return false
        return uri.scheme.equals("https", ignoreCase = true) &&
            uri.host.equals(expectedHost, ignoreCase = true) &&
            uri.rawUserInfo == null &&
            uri.port == -1 &&
            uri.rawQuery == "from=" + baseVersion &&
            uri.rawFragment == null &&
            uri.rawPath == "/v1/delta-download/" + tag
    }

    private fun versionFromTag(tag: String): String =
        if (tag.startsWith("v", ignoreCase = true)) tag.substring(1) else tag
}
