package com.coc.lio

import android.content.Context
import android.content.res.AssetFileDescriptor
import java.io.File
import java.io.FileInputStream
import java.io.FileOutputStream
import java.security.MessageDigest
import java.util.concurrent.ConcurrentHashMap
import org.json.JSONObject

/**
 * Reads individual WebP files directly from the ZIP payload embedded in the APK.
 *
 * The ZIP is stored without a second compression layer. Its index contains the
 * local-file data offsets, allowing random-access extraction without copying or
 * expanding the entire artwork library onto the device.
 */
internal object CocArtworkBundle {
    private const val BUNDLE_ASSET = "coc_artwork_bundle.zip"
    private const val INDEX_ASSET = "coc_artwork_bundle.json"
    private val verifiedFiles = ConcurrentHashMap.newKeySet<String>()
    private val extractionLocks = ConcurrentHashMap<String, Any>()

    @Volatile
    private var cachedIndex: JSONObject? = null

    private fun index(context: Context): JSONObject? {
        cachedIndex?.let { return it }
        return synchronized(this) {
            cachedIndex ?: runCatching {
                context.assets.open(INDEX_ASSET).bufferedReader(Charsets.UTF_8).use {
                    JSONObject(it.readText())
                }.also { parsed ->
                    require(parsed.optInt("schema_version") == 1)
                    require(parsed.optString("bundle_file") == BUNDLE_ASSET)
                    cachedIndex = parsed
                }
            }.getOrNull()
        }
    }

    private fun validPath(path: String): Boolean =
        Regex("""^images/[0-9a-f]{64}\.webp$""").matches(path)

    private fun sha256(file: File): String {
        val digest = MessageDigest.getInstance("SHA-256")
        file.inputStream().buffered().use { input ->
            val buffer = ByteArray(32 * 1024)
            while (true) {
                val count = input.read(buffer)
                if (count < 0) break
                digest.update(buffer, 0, count)
            }
        }
        return digest.digest().joinToString("") { "%02x".format(it) }
    }

    fun materialize(context: Context, assetPath: String?, expectedSha256: String?): File? {
        val path = assetPath?.takeIf(::validPath) ?: return null
        val checksum = expectedSha256?.takeIf { it.matches(Regex("[0-9a-f]{64}")) } ?: return null
        if (path.substringAfterLast('/').removeSuffix(".webp") != checksum) return null

        val archiveIndex = index(context) ?: return null
        val row = archiveIndex.optJSONObject("archive_entries")?.optJSONObject(path) ?: return null
        val offset = row.optLong("offset", -1L)
        val size = row.optLong("size", -1L)
        if (offset < 0L || size <= 0L || size > 12L * 1024L * 1024L ||
            row.optString("sha256") != checksum
        ) return null

        val directory = File(context.filesDir, "coc-artwork")
        val destination = File(directory, "$checksum.webp")
        val lock = extractionLocks.computeIfAbsent(checksum) { Any() }
        synchronized(lock) {
            if (destination.isFile && destination.length() == size) {
                if (checksum in verifiedFiles || runCatching { sha256(destination) == checksum }.getOrDefault(false)) {
                    verifiedFiles.add(checksum)
                    return destination
                }
                destination.delete()
                verifiedFiles.remove(checksum)
            }

            if (!directory.exists() && !directory.mkdirs()) return null
            val temporary = File(directory, "$checksum.webp.part")
            var descriptor: AssetFileDescriptor? = null
            var source: FileInputStream? = null
            try {
                val assetDescriptor = context.assets.openFd(BUNDLE_ASSET)
                descriptor = assetDescriptor
                if (assetDescriptor.length < 0L || offset + size > assetDescriptor.length) return null
                val input = FileInputStream(assetDescriptor.fileDescriptor)
                source = input
                input.channel.position(assetDescriptor.startOffset + offset)

                val digest = MessageDigest.getInstance("SHA-256")
                FileOutputStream(temporary).use { output ->
                    val buffer = ByteArray(32 * 1024)
                    var remaining = size
                    while (remaining > 0L) {
                        val requested = minOf(buffer.size.toLong(), remaining).toInt()
                        val count = input.read(buffer, 0, requested)
                        if (count <= 0) error("Unexpected end of embedded artwork bundle.")
                        output.write(buffer, 0, count)
                        digest.update(buffer, 0, count)
                        remaining -= count
                    }
                    output.fd.sync()
                }

                val actual = digest.digest().joinToString("") { "%02x".format(it) }
                if (actual != checksum || temporary.length() != size) {
                    temporary.delete()
                    return null
                }

                if (!temporary.renameTo(destination)) {
                    temporary.copyTo(destination, overwrite = true)
                    temporary.delete()
                }
                verifiedFiles.add(checksum)
                return destination
            } catch (_: Exception) {
                temporary.delete()
                return null
            } finally {
                runCatching { source?.close() }
                runCatching { descriptor?.close() }
            }
        }
    }
}
