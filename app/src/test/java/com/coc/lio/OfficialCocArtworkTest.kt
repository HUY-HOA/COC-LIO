package com.coc.lio

import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class OfficialCocArtworkTest {
    private fun image(level: String, assetType: String, title: String = "Test artwork") = """
        {
          "level": $level,
          "assetType": "$assetType",
          "assetId": 123,
          "title": "$title",
          "sourceProvider": "Supercell",
          "sourceType": "official_fankit",
          "sourceUrl": "https://media.ffycdn.net/eu/supercell/source.png",
          "url": "https://media.ffycdn.net/eu/supercell/art.png?width=384",
          "verificationStatus": "VERIFIED"
        }
    """.trimIndent()

    private fun manifest(images: String, availability: String = "AVAILABLE") = JSONObject(
        """
        {
          "schema_version": 2,
          "items": {
            "1000001": {
              "availability": "$availability",
              "verificationStatus": "$availability",
              "images": [$images]
            }
          }
        }
        """.trimIndent()
    )

    @Test
    fun resolvesOnlyTheRequestedLevel() {
        val data = manifest(
            image("1", "LEVEL_ARTWORK") + "," + image("2", "LEVEL_ARTWORK")
        )

        val result = OfficialCocArtwork.resolveFromManifest(data, 1000001, 2)

        assertEquals("VERIFIED", result.verificationStatus)
        assertEquals(2, result.resolvedLevel)
        assertEquals("LEVEL_ARTWORK", result.assetType)
        assertTrue(result.isVerified)
    }

    @Test
    fun doesNotFallBackToLevelOneWhenRequestedLevelIsMissing() {
        val data = manifest(image("1", "LEVEL_ARTWORK"))

        val result = OfficialCocArtwork.resolveFromManifest(data, 1000001, 2)

        assertEquals("MISSING_LEVEL_ARTWORK", result.verificationStatus)
        assertNull(result.url)
        assertFalse(result.isVerified)
    }

    @Test
    fun resolvesEntityIconOnlyForLevelAgnosticRequest() {
        val data = manifest(image("null", "ENTITY_ICON"))

        val result = OfficialCocArtwork.resolveFromManifest(data, 1000001, null)

        assertEquals("VERIFIED", result.verificationStatus)
        assertEquals("ENTITY_ICON", result.assetType)
        assertNull(result.resolvedLevel)
        assertTrue(result.isVerified)
    }

    @Test
    fun doesNotUseEntityIconAsLevelArtwork() {
        val data = manifest(image("null", "ENTITY_ICON"))

        val result = OfficialCocArtwork.resolveFromManifest(data, 1000001, 1)

        assertEquals("MISSING_LEVEL_ARTWORK", result.verificationStatus)
        assertNull(result.url)
    }

    @Test
    fun neverDisplaysOfficialImageWhoseLevelIsUnresolvedAgainstGameData() {
        val unresolved = image("22", "UNRESOLVED")
            .replace("\"VERIFIED\"", "\"UNRESOLVED\"")
        val data = manifest(unresolved)

        val result = OfficialCocArtwork.resolveFromManifest(data, 1000001, 22)

        assertEquals("MISSING_LEVEL_ARTWORK", result.verificationStatus)
        assertNull(result.url)
        assertFalse(result.isVerified)
    }

    @Test
    fun reportsUnmatchedItemsAsNotAvailable() {
        val data = manifest("", availability = "NOT_AVAILABLE")

        val result = OfficialCocArtwork.resolveFromManifest(data, 1000001, null)

        assertEquals("NOT_AVAILABLE", result.verificationStatus)
        assertNull(result.url)
    }
}
