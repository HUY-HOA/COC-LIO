package com.coc.lio.data

/**
 * Official Supercell artwork is only enabled after its original Fan Kit/API file
 * and usage terms have been verified and recorded in docs/COC-LIO-ASSET-MANIFEST.md.
 *
 * The former URLs pointed to a community-maintained mirror, not a Supercell
 * distribution channel. They intentionally return no artwork until verified
 * official files are added. UI callers must show neutral in-app placeholders.
 */
@Suppress("UNUSED_PARAMETER")
object CocAssets {
    fun heroImageUrl(heroId: String): String? = null

    fun imageUrl(
        entry: CocUpgradeEntry,
        level: Int = 1,
        gearUp: Boolean = false
    ): String? = null

    fun imageUrls(entry: CocUpgradeEntry): List<String> = emptyList()

    fun imageUrl(item: VillageItem): String? = null
}
