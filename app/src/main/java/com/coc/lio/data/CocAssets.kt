package com.coc.lio.data

/**
 * Official Supercell artwork is only enabled when the exact original file and
 * its Fan Kit/API source are verified and recorded in the asset manifest.
 *
 * The old image URLs pointed to a community-maintained mirror, not a Supercell
 * distribution channel. They remain disabled. Each known entity uses a neutral
 * vector placeholder selected by its exported JSON section (with wall-specific
 * handling); no placeholder is represented as official game artwork.
 */
@Suppress("UNUSED_PARAMETER")
object CocAssets {
    private val placeholderIconBySection = mapOf(
        "buildings" to "ic_coc_buildings",
        "buildings2" to "ic_coc_buildings",
        "traps" to "ic_coc_trap",
        "traps2" to "ic_coc_trap",
        "units" to "ic_coc_swords",
        "units2" to "ic_coc_swords",
        "siege_machines" to "ic_coc_swords",
        "squads" to "ic_coc_swords",
        "heroes" to "ic_coc_hero",
        "heroes2" to "ic_coc_hero",
        "spells" to "ic_coc_spell",
        "pets" to "ic_coc_pet",
        "guardians" to "ic_coc_guardian",
        "equipment" to "ic_coc_equipment",
        "helpers" to "ic_coc_resource"
    )

    fun placeholderIconName(item: VillageItem): String? {
        if (item.dataId == 1000010 || item.dataId == 1000033) return "ic_coc_wall"
        return placeholderIconBySection[item.sectionKey]
    }

    fun heroImageUrl(heroId: String): String? = null

    fun imageUrl(
        entry: CocUpgradeEntry,
        level: Int = 1,
        gearUp: Boolean = false
    ): String? = null

    fun imageUrls(entry: CocUpgradeEntry): List<String> = emptyList()

    fun imageUrl(item: VillageItem): String? = null
}
