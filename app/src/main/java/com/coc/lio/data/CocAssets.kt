package com.coc.lio.data

/**
 * Maps exported Clash of Clans JSON sections to locally bundled neutral vector
 * placeholders. These are COC-LIO UI artwork, not Supercell game assets.
 *
 * Official game artwork must only be added after the original file has been
 * retrieved from a Supercell-owned source and its source is recorded in the
 * asset manifest. This class intentionally exposes no remote image URLs.
 */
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
}
