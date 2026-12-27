package com.coc.lio

import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class OfficialCocArtworkTest {
    private val checksum = "a".repeat(64)
    private val assetPath get() = "images/$checksum.webp"

    private fun image(
        level: String = "2",
        assetType: String = "LEVEL_ARTWORK",
        dataId: Int = 1000001,
        base: String = "home",
        category: String = "troop",
        provider: String = "ClashKing",
        sourceType: String = "clashking_assets",
        verification: String = "VERIFIED",
        path: String = assetPath,
        sha: String = checksum,
        title: String = "Icon_HV_Test_Artwork"
    ): String = """
        {
          "dataId": $dataId,
          "base": "$base",
          "category": "$category",
          "level": $level,
          "assetType": "$assetType",
          "assetPath": "$path",
          "sha256": "$sha",
          "sourceProvider": "$provider",
          "sourceType": "$sourceType",
          "verificationStatus": "$verification",
          "title": "$title"
        }
    """.trimIndent()

    private fun manifest(
        images: String,
        availability: String = "AVAILABLE",
        base: String = "home",
        category: String = "troop"
    ) = JSONObject(
        """
        {
          "schema_version": 1,
          "bundle_file": "coc_artwork_bundle.zip",
          "catalog": {
            "1000001": {
              "name": "Test item",
              "base": "$base",
              "category": "$category",
              "availability": "$availability",
              "images": [$images]
            }
          },
          "archive_entries": {}
        }
        """.trimIndent()
    )

    private fun resolve(
        data: JSONObject,
        base: String = "home",
        category: String = "troop",
        level: Int? = 2
    ) = OfficialCocArtwork.resolveFromManifest(data, 1000001, base, category, level)

    @Test
    fun resolvesOnlyTheExactRequestedLevel() {
        val data = manifest(
            image(level = "1") + "," + image(level = "2")
        )

        val result = resolve(data)

        assertEquals("VERIFIED", result.verificationStatus)
        assertEquals(2, result.resolvedLevel)
        assertEquals(assetPath, result.assetPath)
        assertTrue(result.isVerified)
    }

    @Test
    fun neverFallsBackToAnotherLevel() {
        val data = manifest(image(level = "1"))

        val result = resolve(data, level = 2)

        assertEquals("MISSING_LEVEL_ARTWORK", result.verificationStatus)
        assertNull(result.assetPath)
        assertFalse(result.isVerified)
    }

    @Test
    fun resolvesEntityIconForLevelAgnosticRequest() {
        val data = manifest(image(level = "null", assetType = "ENTITY_ICON"))

        val result = resolve(data, level = null)

        assertEquals("VERIFIED", result.verificationStatus)
        assertEquals("ENTITY_ICON", result.assetType)
        assertNull(result.resolvedLevel)
        assertTrue(result.isVerified)
    }

    @Test
    fun usesEntityIconForTroopWhenNoExactLevelArtExists() {
        val data = manifest(image(level = "null", assetType = "ENTITY_ICON"))

        val result = resolve(data, category = "troop", level = 8)

        assertEquals("VERIFIED", result.verificationStatus)
        assertEquals("ENTITY_ICON", result.assetType)
        assertNull(result.resolvedLevel)
        assertTrue(result.isVerified)
    }

    @Test
    fun doesNotUseEntityIconAsBuildingLevelArtwork() {
        val data = manifest(
            image(level = "null", assetType = "ENTITY_ICON", category = "defense"),
            category = "defense"
        )

        val result = resolve(data, category = "defense", level = 1)

        assertEquals("MISSING_LEVEL_ARTWORK", result.verificationStatus)
        assertNull(result.assetPath)
    }

    @Test
    fun rejectsManifestBaseMismatch() {
        val data = manifest(
            image(level = "null", assetType = "ENTITY_ICON", base = "builder"),
            base = "builder"
        )

        val result = resolve(data, base = "home", level = null)

        assertEquals("INVALID_MAPPING", result.verificationStatus)
        assertNull(result.assetPath)
    }

    @Test
    fun rejectsManifestCategoryMismatch() {
        val data = manifest(
            image(level = "null", assetType = "ENTITY_ICON", category = "defense"),
            category = "defense"
        )

        val result = resolve(data, category = "troop", level = null)

        assertEquals("INVALID_MAPPING", result.verificationStatus)
        assertNull(result.assetPath)
    }

    @Test
    fun rejectsImageForDifferentDataId() {
        val data = manifest(image(dataId = 1000002, level = "null", assetType = "ENTITY_ICON"))

        val result = resolve(data, level = null)

        assertEquals("NO_ENTITY_ICON", result.verificationStatus)
        assertNull(result.assetPath)
    }

    @Test
    fun rejectsBuilderBaseImageForHomeItem() {
        val data = manifest(
            image(level = "null", assetType = "ENTITY_ICON", base = "builder"),
            base = "home"
        )

        val result = resolve(data, base = "home", level = null)

        assertEquals("NO_ENTITY_ICON", result.verificationStatus)
        assertNull(result.assetPath)
    }

    @Test
    fun rejectsUnverifiedImages() {
        val data = manifest(image(verification = "NEEDS_REVIEW"))

        val result = resolve(data)

        assertEquals("MISSING_LEVEL_ARTWORK", result.verificationStatus)
        assertNull(result.assetPath)
    }

    @Test
    fun rejectsUnknownImageProvider() {
        val data = manifest(
            image(provider = "Unknown CDN", sourceType = "community_mirror")
        )

        val result = resolve(data)

        assertEquals("INVALID_SOURCE", result.verificationStatus)
        assertNull(result.assetPath)
    }

    @Test
    fun acceptsSupercellArtworkOnlyWhenItsDeclaredBaseMatches() {
        val data = manifest(
            image(
                provider = "Supercell",
                sourceType = "official_fankit",
                title = "Building_HV_Test_Item_level_2"
            )
        )

        val result = resolve(data, category = "troop", level = 2)

        assertEquals("VERIFIED", result.verificationStatus)
        assertEquals("Supercell", result.sourceProvider)
        assertTrue(result.isVerified)
    }

    @Test
    fun rejectsSupercellArtworkWithWrongDeclaredBase() {
        val data = manifest(
            image(
                provider = "Supercell",
                sourceType = "official_fankit",
                title = "Building_BB_Test_Item_level_2"
            )
        )

        val result = resolve(data)

        assertEquals("INVALID_MAPPING", result.verificationStatus)
        assertNull(result.assetPath)
    }

    @Test
    fun rejectsHashOrPathMismatch() {
        val data = manifest(
            image(path = "images/bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb.webp", sha = checksum)
        )

        val result = resolve(data)

        assertEquals("INVALID_SOURCE", result.verificationStatus)
        assertNull(result.assetPath)
    }

    @Test
    fun rejectsMissingOrUnsupportedManifest() {
        assertEquals(
            "INVALID_MANIFEST",
            OfficialCocArtwork.resolveFromManifest(null, 1000001, "home", "troop", 1)
                .verificationStatus
        )

        val unsupported = JSONObject("""{"schema_version": 2}""")
        assertEquals(
            "INVALID_MANIFEST",
            OfficialCocArtwork.resolveFromManifest(unsupported, 1000001, "home", "troop", 1)
                .verificationStatus
        )
    }

    @Test
    fun reportsMissingCatalogueItems() {
        val data = manifest("", availability = "NOT_AVAILABLE")

        val result = resolve(data, level = null)

        assertEquals("NOT_AVAILABLE", result.verificationStatus)
        assertNull(result.assetPath)
    }
}
