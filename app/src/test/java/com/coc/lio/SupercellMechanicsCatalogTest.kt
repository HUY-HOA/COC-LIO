package com.coc.lio

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class SupercellMechanicsCatalogTest {
    private fun record(
        name: String,
        globalId: String = "",
        table: String = "logic/buildings.csv",
        fields: Map<String, String> = mapOf("AttackSpeed" to "1000"),
        sourceRow: Int = 1
    ) = SupercellMechanicsRecord(
        table = table,
        name = name,
        globalId = globalId,
        tid = "TID_" + name.uppercase().replace(' ', '_'),
        levelField = "BuildingLevel",
        level = "1",
        sourceRow = sourceRow,
        fields = fields,
        linksJson = "{}",
        derived = emptyMap()
    )

    @Test
    fun searchReturnsEveryMatchBeyondOldTwoHundredItemLimit() {
        val records = (1..350).map { record("Defense " + it, globalId = it.toString(), sourceRow = it) }
        val results = SupercellMechanicsCatalog.search(records, "AttackSpeed", "all", emptyMap())
        assertEquals(350, results.size)
    }

    @Test
    fun searchMatchesVietnameseLocalizedNamesWithoutDiacritics() {
        val tower = record("Archer Tower", globalId = "1001")
        val results = SupercellMechanicsCatalog.search(
            listOf(tower), "thap cung", "buildings", mapOf("1001" to "Tháp Cung")
        )
        assertEquals(listOf(tower), results)
    }

    @Test
    fun searchFindsIdentifiersTablesFieldsAndRawValues() {
        val row = record(
            name = "Firecracker Tower",
            globalId = "70001",
            table = "logic/special_abilities.csv",
            fields = mapOf("AttackSpeed" to "1792", "Damage" to "483")
        )
        assertEquals(listOf(row), SupercellMechanicsCatalog.search(listOf(row), "70001", "all", emptyMap()))
        assertEquals(listOf(row), SupercellMechanicsCatalog.search(listOf(row), "special abilities", "all", emptyMap()))
        assertEquals(listOf(row), SupercellMechanicsCatalog.search(listOf(row), "1792", "all", emptyMap()))
    }

    @Test
    fun categoryFiltersClassifyCoreGameplayTables() {
        assertEquals("buildings", SupercellMechanicsCatalog.categoryForTable("logic/buildings.csv"))
        assertEquals("buildings", SupercellMechanicsCatalog.categoryForTable("logic/capital_buildings.csv"))
        assertEquals("troops", SupercellMechanicsCatalog.categoryForTable("logic/characters.csv"))
        assertEquals("troops", SupercellMechanicsCatalog.categoryForTable("logic/pets.csv"))
        assertEquals("troops", SupercellMechanicsCatalog.categoryForTable("logic/guardians.csv"))
        assertEquals("traps", SupercellMechanicsCatalog.categoryForTable("logic/traps.csv"))
        assertEquals("traps", SupercellMechanicsCatalog.categoryForTable("logic/capital_traps.csv"))
        assertEquals("weapons", SupercellMechanicsCatalog.categoryForTable("logic/weapons.csv"))
        assertEquals("heroes", SupercellMechanicsCatalog.categoryForTable("logic/heroes.csv"))
        assertEquals("abilities", SupercellMechanicsCatalog.categoryForTable("logic/special_abilities.csv"))
        assertEquals("projectiles", SupercellMechanicsCatalog.categoryForTable("logic/projectiles.csv"))
        assertEquals("spells", SupercellMechanicsCatalog.categoryForTable("logic/spells.csv"))
        assertEquals("modules", SupercellMechanicsCatalog.categoryForTable("logic/seasonal_defense.csv"))
        assertEquals("modules", SupercellMechanicsCatalog.categoryForTable("logic/seasonal_defense_modules.csv"))
        assertEquals("modules", SupercellMechanicsCatalog.categoryForTable("logic/seasonal_defense_archetypes.csv"))
        assertEquals("modifiers", SupercellMechanicsCatalog.categoryForTable("logic/battle_modifiers.csv"))
        assertEquals("items", SupercellMechanicsCatalog.categoryForTable("logic/expendable_combat_items.csv"))
        assertEquals("items", SupercellMechanicsCatalog.categoryForTable("logic/character_items.csv"))
    }

    @Test
    fun categoryFilterDoesNotLeakOtherTables() {
        val building = record("Archer Tower")
        val ability = record("Tower Attack", table = "logic/special_abilities.csv")
        val results = SupercellMechanicsCatalog.search(
            listOf(building, ability), "", "abilities", emptyMap()
        )
        assertEquals(listOf(ability), results)
        assertTrue(results.none { it.categoryKey == "buildings" })
    }
}
