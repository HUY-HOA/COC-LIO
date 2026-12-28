package com.coc.lio

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL

internal data class CocLioReleaseCheck(
    val latestVersion: String?,
    val releaseUrl: String?,
    val updateAvailable: Boolean,
    val message: String
)

internal object CocLioReleaseChecker {
    private const val LATEST_RELEASE_URL =
        "https://api.github.com/repos/HUY-HOA/COC-LIO/releases/latest"
    private const val MAX_RESPONSE_BYTES = 256 * 1024

    suspend fun check(currentVersion: String): CocLioReleaseCheck = withContext(Dispatchers.IO) {
        val connection = (URL(LATEST_RELEASE_URL).openConnection() as HttpURLConnection).apply {
            requestMethod = "GET"
            connectTimeout = 8_000
            readTimeout = 8_000
            setRequestProperty("Accept", "application/vnd.github+json")
            setRequestProperty("User-Agent", "COC-LIO-Android")
        }

        try {
            val status = connection.responseCode
            if (status != HttpURLConnection.HTTP_OK) {
                return@withContext CocLioReleaseCheck(
                    latestVersion = null,
                    releaseUrl = null,
                    updateAvailable = false,
                    message = "Không kiểm tra được phiên bản mới (HTTP $status). Hãy thử lại sau."
                )
            }

            val declaredLength = connection.getHeaderField("Content-Length")?.toLongOrNull() ?: -1L
            if (declaredLength > MAX_RESPONSE_BYTES) {
                return@withContext CocLioReleaseCheck(
                    latestVersion = null,
                    releaseUrl = null,
                    updateAvailable = false,
                    message = "Dữ liệu phiên bản từ GitHub vượt quá giới hạn an toàn."
                )
            }

            val bytes = connection.inputStream.use { input ->
                val output = java.io.ByteArrayOutputStream()
                val buffer = ByteArray(8 * 1024)
                var total = 0
                while (true) {
                    val read = input.read(buffer)
                    if (read < 0) break
                    total += read
                    if (total > MAX_RESPONSE_BYTES) {
                        throw IllegalStateException("Dữ liệu phiên bản vượt quá giới hạn an toàn.")
                    }
                    output.write(buffer, 0, read)
                }
                output.toByteArray()
            }

            val release = JSONObject(bytes.toString(Charsets.UTF_8))
            if (release.optBoolean("draft") || release.optBoolean("prerelease")) {
                return@withContext CocLioReleaseCheck(
                    latestVersion = null,
                    releaseUrl = null,
                    updateAvailable = false,
                    message = "GitHub chưa có bản phát hành ổn định để kiểm tra."
                )
            }

            val tag = release.optString("tag_name").trim()
            val url = release.optString("html_url").trim()
            if (tag.isBlank() || !url.startsWith("https://github.com/HUY-HOA/COC-LIO/releases/")) {
                return@withContext CocLioReleaseCheck(
                    latestVersion = null,
                    releaseUrl = null,
                    updateAvailable = false,
                    message = "Thông tin bản phát hành không hợp lệ."
                )
            }

            val latest = tag.removePrefix("v")
            val newer = isNewerVersion(latest, currentVersion)
                ?: return@withContext CocLioReleaseCheck(
                    latestVersion = latest,
                    releaseUrl = url,
                    updateAvailable = false,
                    message = "Không thể so sánh phiên bản hiện tại với bản phát hành mới nhất."
                )

            if (newer) {
                CocLioReleaseCheck(
                    latestVersion = latest,
                    releaseUrl = url,
                    updateAvailable = true,
                    message = "Đã có COC-LIO v$latest. Mở GitHub Releases để xem ghi chú và tải APK."
                )
            } else {
                CocLioReleaseCheck(
                    latestVersion = latest,
                    releaseUrl = url,
                    updateAvailable = false,
                    message = "Bạn đang dùng phiên bản mới nhất (v$currentVersion)."
                )
            }
        } catch (error: Exception) {
            CocLioReleaseCheck(
                latestVersion = null,
                releaseUrl = null,
                updateAvailable = false,
                message = "Không thể kết nối để kiểm tra cập nhật. Hãy kiểm tra Internet rồi thử lại."
            )
        } finally {
            connection.disconnect()
        }
    }

    internal fun isNewerVersion(latest: String, current: String): Boolean? {
        val latestParts = parseVersion(latest) ?: return null
        val currentParts = parseVersion(current) ?: return null
        val count = maxOf(latestParts.size, currentParts.size)
        for (index in 0 until count) {
            val left = latestParts.getOrElse(index) { 0 }
            val right = currentParts.getOrElse(index) { 0 }
            if (left != right) return left > right
        }
        return false
    }

    private fun parseVersion(value: String): List<Int>? {
        val normalized = value.trim().removePrefix("v")
        val parts = normalized.split(".")
        if (parts.size !in 2..4 || parts.any { it.isEmpty() || it.length > 9 || !it.all(Char::isDigit) }) {
            return null
        }
        return parts.map { it.toIntOrNull() ?: return null }
    }
}
