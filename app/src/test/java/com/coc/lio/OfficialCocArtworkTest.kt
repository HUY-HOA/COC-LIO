package com.coc.lio

import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class OfficialCocArtworkTest {
    private fun image(
        level: String,
        assetType: String,
        title: String = "Icon_HV_Test_artwork",
        sourceUrl: String = "https://media.ffycdn.net/eu/supercell/source.png?width={width}"
    ) = """
        {
          "level": $level,
          "assetType": "$assetType",
          "assetId": 123,
          "title": "$title",
          "sourceProvider": "Supercell",
          "sourceType": "official_fankit",
          "sourceUrl": "$sourceUrl",
          "url": "https://media.ffycdn.net/eu/supercell/art.png?width=384",
          "verificationStatus": "VERIFIED"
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
          "schema_version": 2,
          "items": {
            "1000001": {
              "name": "Test item",
              "base": "$base",
              "category": "$category",
              "availability": "$availability",
              "verificationStatus": "$availability",
              "images": [$images]
            }
          }
        }
        """.trimIndent()
    )

    private fun resolve(
        data: JSONObject,
        base: String = "home",
        category: String = "troop",
        level: Int? = 2
    ) = OfficialCocArtwork.resolveFromManifest(
        data, 1000001, base, category, level
    )

    @Test
    fun resolvesOnlyTheRequestedLevel() {
        val data = manifest(
            image("1", "LEVEL_ARTWORK") + "," + image("2", "LEVEL_ARTWORK")
        )

        val result = resolve(data)

        assertEquals("VERIFIED", result.verificationStatus)
        assertEquals(2, result.resolvedLevel)
        assertEquals("LEVEL_ARTWORK", result.assetType)
        assertTrue(result.isVerified)
    }

    @Test
    fun doesNotFallBackToLevelOneWhenRequestedLevelIsMissing() {
        val data = manifest(image("1", "LEVEL_ARTWORK"))

        val result = resolve(data)

        assertEquals("MISSING_LEVEL_ARTWORK", result.verificationStatus)
        assertNull(result.url)
        assertFalse(result.isVerified)
    }

    @Test
    fun resolvesEntityIconOnlyForLevelAgnosticRequest() {
        val data = manifest(image("null", "ENTITY_ICON"))

        val result = resolve(data, level = null)

        assertEquals("VERIFIED", result.verificationStatus)
        assertEquals("ENTITY_ICON", result.assetType)
        assertNull(result.resolvedLevel)
        assertTrue(result.isVerified)
    }

    @Test
    fun doesNotUseEntityIconAsLevelArtwork() {
        val data = manifest(image("null", "ENTITY_ICON"))

        val result = resolve(data, level = 1)

        assertEquals("MISSING_LEVEL_ARTWORK", result.verificationStatus)
        assertNull(result.url)
    }

    @Test
    fun neverDisplaysOfficialImageWhoseLevelIsUnresolvedAgainstGameData() {
        val unresolved = image("22", "UNRESOLVED")
            .replace("\"VERIFIED\"", "\"UNRESOLVED\"")
        val data = manifest(unresolved)

        val result = resolve(data, level = 22)

        assertEquals("MISSING_LEVEL_ARTWORK", result.verificationStatus)
        assertNull(result.url)
        assertFalse(result.isVerified)
    }

    @Test
    fun rejectsManifestBaseMismatch() {
        val data = manifest(image("null", "ENTITY_ICON"), base = "builder")

        val result = resolve(data, base = "home", level = null)

        assertEquals("INVALID_MAPPING", result.verificationStatus)
        assertNull(result.url)
    }

    @Test
    fun rejectsManifestCategoryMismatch() {
        val data = manifest(image("null", "ENTITY_ICON"), category = "defense")

        val result = resolve(data, category = "troop", level = null)

        assertEquals("INVALID_MAPPING", result.verificationStatus)
        assertNull(result.url)
    }

    @Test
    fun rejectsBuilderBaseAssetForHomeVillageBabyDragon() {
        val data = manifest(
            image("null", "ENTITY_ICON", title = "Icon_BB_Baby_Dragon"),
            base = "home",
            category = "troop"
        )

        val result = resolve(data, base = "home", level = null)

        assertEquals("INVALID_MAPPING", result.verificationStatus)
        assertNull(result.url)
    }

    @Test
    fun doesNotUseDruidBearFormAsDruidLevelArtwork() {
        val data = manifest(
            image("6", "LEVEL_ARTWORK", title = "Troop_HV_Druid_Bear_lvl6"),
            base = "home",
            category = "troop"
        )

        val result = resolve(data, level = 6)

        assertEquals("MISSING_LEVEL_ARTWORK", result.verificationStatus)
        assertNull(result.url)
    }

    @Test
    fun doesNotInferSeveralLevelsFromBuilderHutAssetTitle() {
        val data = manifest(
            image("2", "LEVEL_ARTWORK", title = "Building_HV_Builder_Hut_Level_2_3_4"),
            base = "home",
            category = "defense"
        )

        val result = resolve(data, category = "defense", level = 2)

        assertEquals("MISSING_LEVEL_ARTWORK", result.verificationStatus)
        assertNull(result.url)
    }


    @Test
    fun rejectsVerifiedAssetWhenTitleDoesNotDeclareBase() {
        val data = manifest(
            image("null", "ENTITY_ICON", title = "Hero_Equipment_Test_Item"),
            base = "home",
            category = "troop"
        )

        val result = resolve(data, base = "home", level = null)

        assertEquals("INVALID_MAPPING", result.verificationStatus)
        assertNull(result.url)
    }

    @Test
    fun acceptsFanKitSourceUrlWithWidthTemplate() {
        val data = manifest(
            image("2", "LEVEL_ARTWORK", sourceUrl = "https://media.ffycdn.net/eu/supercell/source.png?width={width}")
        )

        val result = resolve(data)

        assertEquals("VERIFIED", result.verificationStatus)
        assertTrue(result.isVerified)
    }

    @Test
    fun reportsUnmatchedItemsAsNotAvailable() {
        val data = manifest("", availability = "NOT_AVAILABLE")

        val result = resolve(data, level = null)

        assertEquals("NOT_AVAILABLE", result.verificationStatus)
        assertNull(result.url)
    }
}
