package com.coc.lio

import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertThrows
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Test
import java.io.DataOutputStream
import java.io.File
import java.io.FileOutputStream
import java.io.IOException
import java.util.zip.GZIPOutputStream

class LioDeltaApplierTest {
    @Test
    fun reconstructsTargetFromCopyAndLiteralOperations() {
        withTempDirectory { directory ->
            val base = File(directory, "base.apk").apply {
                writeBytes("0123456789abcdef".toByteArray(Charsets.US_ASCII))
            }
            val target = "2345XYZ89ab".toByteArray(Charsets.US_ASCII)
            val patch = File(directory, "update.lio.gz")
            val output = File(directory, "rebuilt.apk")

            writePatch(patch, target.size.toLong()) { data ->
                data.writeByte(COPY)
                data.writeLong(2L)
                data.writeInt(4)

                data.writeByte(DATA)
                data.writeInt(3)
                data.write("XYZ".toByteArray(Charsets.US_ASCII))

                data.writeByte(COPY)
                data.writeLong(8L)
                data.writeInt(4)

                data.writeByte(END)
            }

            LioDeltaApplier.apply(base, patch.inputStream(), output, target.size.toLong())

            assertArrayEquals(target, output.readBytes())
        }
    }

    @Test
    fun rejectsLiteralRecordLargerThanTheShared256KiBLimitAndDeletesPartialOutput() {
        withTempDirectory { directory ->
            val base = File(directory, "base.apk").apply { writeBytes(byteArrayOf(1, 2, 3)) }
            val patch = File(directory, "oversized.lio.gz")
            val output = File(directory, "partial.apk").apply { writeText("old partial output") }
            val invalidLength = 256 * 1024 + 1

            writePatch(patch, invalidLength.toLong()) { data ->
                data.writeByte(DATA)
                data.writeInt(invalidLength)
                data.writeByte(1)
            }

            assertThrows(IOException::class.java) {
                LioDeltaApplier.apply(base, patch.inputStream(), output, invalidLength.toLong())
            }
            assertFalse("invalid patch must not leave a partial APK", output.exists())
        }
    }

    @Test
    fun rejectsCopyReferencesOutsideTheInstalledApk() {
        withTempDirectory { directory ->
            val base = File(directory, "base.apk").apply { writeBytes(ByteArray(16)) }
            val patch = File(directory, "bad-copy.lio.gz")
            val output = File(directory, "rebuilt.apk")

            writePatch(patch, 2L) { data ->
                data.writeByte(COPY)
                data.writeLong(15L)
                data.writeInt(2)
                data.writeByte(END)
            }

            assertThrows(IOException::class.java) {
                LioDeltaApplier.apply(base, patch.inputStream(), output, 2L)
            }
            assertFalse(output.exists())
        }
    }

    @Test
    fun rejectsMismatchedTargetSizeAndTrailingData() {
        withTempDirectory { directory ->
            val base = File(directory, "base.apk").apply { writeBytes(byteArrayOf(7, 8, 9)) }
            val mismatchPatch = File(directory, "mismatch.lio.gz")
            val trailingPatch = File(directory, "trailing.lio.gz")
            val output = File(directory, "rebuilt.apk")

            writePatch(mismatchPatch, 2L) { data -> data.writeByte(END) }
            assertThrows(IOException::class.java) {
                LioDeltaApplier.apply(base, mismatchPatch.inputStream(), output, 3L)
            }
            assertFalse(output.exists())

            writePatch(trailingPatch, 1L) { data ->
                data.writeByte(DATA)
                data.writeInt(1)
                data.writeByte(42)
                data.writeByte(END)
                data.writeByte(99)
            }
            assertThrows(IOException::class.java) {
                LioDeltaApplier.apply(base, trailingPatch.inputStream(), output, 1L)
            }
            assertFalse(output.exists())
        }
    }

    @Test
    fun reconstructsThePatchGeneratedByPythonInAndroidValidationWorkflow() {
        val sourcePath = System.getenv("LIO_DELTA_TEST_SOURCE")
        val patchPath = System.getenv("LIO_DELTA_TEST_PATCH")
        val targetPath = System.getenv("LIO_DELTA_TEST_TARGET")
        assumeTrue(
            "Python-generated interoperability fixture is supplied by CI",
            !sourcePath.isNullOrBlank() && !patchPath.isNullOrBlank() && !targetPath.isNullOrBlank()
        )

        val source = File(requireNotNull(sourcePath))
        val patch = File(requireNotNull(patchPath))
        val target = File(requireNotNull(targetPath))
        assertTrue(source.isFile && source.length() > 0L)
        assertTrue(patch.isFile && patch.length() > 0L)
        assertTrue(target.isFile && target.length() > 0L)

        withTempDirectory { directory ->
            val output = File(directory, "python-generated-rebuilt.apk")
            LioDeltaApplier.apply(source, patch.inputStream(), output, target.length())
            assertEquals(target.length(), output.length())
            assertArrayEquals(target.readBytes(), output.readBytes())
        }
    }

    private fun writePatch(
        file: File,
        targetSize: Long,
        writeOperations: (DataOutputStream) -> Unit
    ) {
        GZIPOutputStream(FileOutputStream(file)).use { gzip ->
            DataOutputStream(gzip).use { data ->
                data.write("LIODELTA1".toByteArray(Charsets.US_ASCII))
                data.writeLong(targetSize)
                writeOperations(data)
            }
        }
    }

    private fun withTempDirectory(block: (File) -> Unit) {
        val directory = kotlin.io.path.createTempDirectory("lio-delta-test").toFile()
        try {
            block(directory)
        } finally {
            directory.deleteRecursively()
        }
    }

    private companion object {
        const val COPY = 0
        const val DATA = 1
        const val END = 255
    }
}
