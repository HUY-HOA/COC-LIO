package com.coc.lio

import android.content.Context
import android.util.Base64
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.FilterChip
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.coc.lio.data.CocUpgradeCatalog
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.io.ByteArrayInputStream
import java.io.IOException
import java.text.Normalizer
import java.util.Locale
import java.util.zip.GZIPInputStream

internal data class SupercellMechanicsRecord(
    val table: String,
    val name: String,
    val globalId: String,
    val tid: String,
    val levelField: String,
    val level: String,
    val sourceRow: Int,
    val fields: Map<String, String>,
    val linksJson: String,
    val derived: Map<String, String>
) {
    val categoryKey: String
        get() = SupercellMechanicsCatalog.categoryForTable(table)

    val categoryLabel: String
        get() = SupercellMechanicsCatalog.categoryLabel(categoryKey)
}

internal data class SupercellMechanicsFieldMetadata(
    val declaredType: String,
    val category: String,
    val effectiveRecordCount: Int
)

internal data class SupercellMechanicsSnapshot(
    val version: String,
    val fingerprint: String,
    val source: String,
    val records: List<SupercellMechanicsRecord>,
    val fieldMetadata: Map<String, SupercellMechanicsFieldMetadata>
)

internal object SupercellMechanicsCatalog {
    private const val ASSET_DIRECTORY = "supercell-mechanics"
    private val PART_PATTERN = Regex("mechanics-v(\\d+\\.\\d+\\.\\d+)\\.part-(\\d{2})\\.b64")

    @Volatile
    private var cached: SupercellMechanicsSnapshot? = null

    fun load(context: Context): SupercellMechanicsSnapshot {
        cached?.let { return it }
        return synchronized(this) {
            cached ?: decode(context.applicationContext).also { cached = it }
        }
    }

    private fun decode(context: Context): SupercellMechanicsSnapshot {
        val parts = context.assets.list(ASSET_DIRECTORY).orEmpty()
            .filter { PART_PATTERN.matches(it) }
            .sorted()
        if (parts.isEmpty()) {
            throw IOException("Thiếu dữ liệu cơ chế Supercell được đóng gói trong ứng dụng.")
        }
        val partMatches = parts.mapNotNull(PART_PATTERN::matchEntire)
        if (partMatches.size != parts.size) {
            throw IOException("Tên các phần dữ liệu cơ chế Supercell không hợp lệ.")
        }
        val assetVersions = partMatches.map { it.groupValues[1] }.distinct()
        if (assetVersions.size != 1) {
            throw IOException("Các phần dữ liệu cơ chế Supercell không cùng phiên bản.")
        }
        val partIndexes = partMatches.map { it.groupValues[2].toInt() }
        if (partIndexes != partIndexes.indices.toList()) {
            throw IOException("Gói dữ liệu cơ chế Supercell bị thiếu hoặc sai thứ tự phần.")
        }
        val assetVersion = assetVersions.single()

        val encoded = buildString {
            parts.forEach { part ->
                context.assets.open("$ASSET_DIRECTORY/$part").bufferedReader(Charsets.US_ASCII).use {
                    append(it.readText().trim())
                }
            }
        }
        val compressed = try {
            Base64.decode(encoded, Base64.NO_WRAP)
        } catch (error: IllegalArgumentException) {
            throw IOException("Dữ liệu cơ chế Supercell bị lỗi mã hóa.", error)
        }
        val jsonText = GZIPInputStream(ByteArrayInputStream(compressed)).bufferedReader(Charsets.UTF_8).use {
            it.readText()
        }
        val root = JSONObject(jsonText)
        val version = root.optString("version")
        if (version != assetVersion) {
            throw IOException("Phiên bản dữ liệu bên trong không khớp tên gói asset.")
        }
        val fingerprint = root.optString("fingerprint").lowercase(Locale.ROOT)
        if (!Regex("[0-9a-f]{40}").matches(fingerprint)) {
            throw IOException("Fingerprint Supercell trong gói dữ liệu không hợp lệ.")
        }
        val array = root.optJSONArray("records")
            ?: throw IOException("Gói dữ liệu cơ chế Supercell thiếu danh sách bản ghi.")
        if (array.length() < 9000 || root.optInt("record_count", array.length()) != array.length()) {
            throw IOException("Số lượng bản ghi trong gói dữ liệu cơ chế Supercell không hợp lệ.")
        }
        val records = ArrayList<SupercellMechanicsRecord>(array.length())

        for (index in 0 until array.length()) {
            val row = array.optJSONObject(index) ?: continue
            val mechanics = row.optJSONObject("m") ?: JSONObject()
            val fields = mechanics.toStringMap()
            if (fields.isEmpty()) continue
            val derived = (row.optJSONObject("d") ?: JSONObject()).toStringMap()
            records += SupercellMechanicsRecord(
                table = row.optString("t"),
                name = row.optString("n"),
                globalId = row.optString("g"),
                tid = row.optString("i"),
                levelField = row.optString("lf"),
                level = row.optString("l"),
                sourceRow = row.optInt("r", -1),
                fields = fields,
                linksJson = (row.optJSONObject("k") ?: JSONObject()).toString(),
                derived = derived
            )
        }
        if (records.size != array.length()) {
            throw IOException("Có bản ghi cơ chế bị rỗng hoặc không thể giải mã.")
        }
        val fieldValueCount = records.sumOf { it.fields.size }
        if (fieldValueCount < 100000 ||
            root.optInt("mechanics_field_value_count", fieldValueCount) != fieldValueCount
        ) {
            throw IOException("Số lượng giá trị cơ chế trong gói dữ liệu không khớp.")
        }
        val metadataArray = root.optJSONArray("field_metadata")
            ?: throw IOException("Gói dữ liệu thiếu metadata của các trường cơ chế.")
        val fieldMetadata = buildMap {
            for (index in 0 until metadataArray.length()) {
                val item = metadataArray.optJSONObject(index) ?: continue
                val table = item.optString("table")
                val field = item.optString("field")
                if (table.isBlank() || field.isBlank()) continue
                put(
                    "$table::$field",
                    SupercellMechanicsFieldMetadata(
                        declaredType = item.optString("declared_type"),
                        category = item.optString("category"),
                        effectiveRecordCount = item.optInt("effective_record_count")
                    )
                )
            }
        }
        if (fieldMetadata.size < 800) {
            throw IOException("Metadata trường cơ chế không đầy đủ.")
        }
        return SupercellMechanicsSnapshot(
            version = version,
            fingerprint = fingerprint,
            source = root.optString("source"),
            records = records,
            fieldMetadata = fieldMetadata
        )
    }

    fun categoryForTable(table: String): String {
        val name = table.substringAfterLast('/').removeSuffix(".csv")
        return when (name) {
            "buildings", "capital_buildings" -> "buildings"
            "traps", "capital_traps" -> "traps"
            "weapons" -> "weapons"
            "characters", "capital_characters", "pets", "guardians", "squads", "capital_squads" -> "troops"
            "heroes" -> "heroes"
            "special_abilities" -> "abilities"
            "projectiles", "capital_projectiles" -> "projectiles"
            "spells", "capital_spells" -> "spells"
            "seasonal_defense", "seasonal_defense_archetypes", "seasonal_defense_modules" -> "modules"
            "battle_modifiers" -> "modifiers"
            "character_items", "expendable_combat_items" -> "items"
            else -> "other"
        }
    }

    fun categoryLabel(key: String): String = when (key) {
        "buildings" -> "Công trình"
        "traps" -> "Bẫy"
        "weapons" -> "Vũ khí"
        "troops" -> "Quân"
        "heroes" -> "Anh hùng"
        "abilities" -> "Kỹ năng"
        "projectiles" -> "Đạn"
        "spells" -> "Thần chú"
        "modules" -> "Module phòng thủ"
        "modifiers" -> "Bộ sửa đổi trận"
        "items" -> "Vật phẩm chiến đấu"
        else -> "Khác"
    }

    fun search(
        records: List<SupercellMechanicsRecord>,
        query: String,
        category: String,
        localizedNames: Map<String, String>
    ): List<SupercellMechanicsRecord> {
        val normalized = normalize(query)
        return records.asSequence()
            .filter { category == "all" || it.categoryKey == category }
            .filter { record ->
                if (normalized.isBlank()) true else {
                    val searchable = buildString {
                        append(record.name).append(' ')
                        append(localizedNames[record.globalId].orEmpty()).append(' ')
                        append(record.globalId).append(' ').append(record.tid).append(' ')
                        append(record.table)
                        record.fields.forEach { (field, value) ->
                            append(' ').append(field).append(' ').append(value)
                        }
                        append(' ').append(record.linksJson)
                        record.derived.forEach { (field, value) ->
                            append(' ').append(field).append(' ').append(value)
                        }
                    }
                    val normalizedText = normalize(searchable)
                    normalized.split(' ').all { token -> normalizedText.contains(token) }
                }
            }
            .sortedWith(
                compareBy<SupercellMechanicsRecord> {
                    when {
                        normalized.isNotBlank() && normalize(it.name) == normalized -> 0
                        normalized.isNotBlank() && it.globalId == query.trim() -> 1
                        else -> 2
                    }
                }.thenBy { it.name.lowercase(Locale.ROOT) }
                    .thenBy { it.level.toIntOrNull() ?: Int.MAX_VALUE }
            )
            .toList()
    }

    private fun normalize(value: String): String =
        Normalizer.normalize(value.lowercase(Locale.ROOT).replace('đ', 'd'), Normalizer.Form.NFD)
            .replace(Regex("\\p{M}+"), "")
            .replace(Regex("[^a-z0-9]+"), " ")
            .trim()
}

private fun JSONObject.toStringMap(): Map<String, String> = buildMap {
    val keys = keys()
    while (keys.hasNext()) {
        val key = keys.next()
        val value = opt(key)
        if (value != null && value != JSONObject.NULL) put(key, value.toString())
    }
}

private fun mechanicDisplayName(record: SupercellMechanicsRecord, localizedNames: Map<String, String>): String =
    localizedNames[record.globalId]?.takeIf {
        it.isNotBlank() && !it.equals(record.name, ignoreCase = true)
    } ?: record.name.ifBlank {
        record.globalId.ifBlank { record.tid.ifBlank { "Bản ghi #" + record.sourceRow } }
    }

private fun derivedMechanicLabel(field: String): String = when (field) {
    "attack_interval_seconds_assuming_ms" -> "Chu kỳ tấn công ước tính (giả định AttackSpeed tính bằng ms)"
    "attacks_per_second_assuming_ms" -> "Số lần tấn công/giây ước tính (giả định ms)"
    "alt_attack_interval_seconds_assuming_ms" -> "Chu kỳ tấn công phụ ước tính (giả định ms)"
    "alt_attacks_per_second_assuming_ms" -> "Số lần tấn công phụ/giây ước tính (giả định ms)"
    "damage_per_hit_estimate_assuming_attack_speed_ms" -> "Sát thương mỗi lần đánh ước tính"
    "damage_per_hit_estimate_formula" -> "Công thức ước tính"
    else -> field
}


internal fun mechanicsLinkStatus(
    resolved: Boolean,
    hasLevelMatch: Boolean,
    levelMatch: Boolean
): String = when {
    !resolved -> "chưa nối"
    hasLevelMatch && !levelMatch -> "đã nối tham chiếu • cấp dự phòng"
    hasLevelMatch -> "đã nối đúng cấp"
    else -> "đã nối"
}

private fun mechanicsLevelMappingLabel(value: String): String = when (value) {
    "exact" -> "khớp chính xác"
    "matched_by_fallback_search" -> "khớp qua dò dự phòng"
    "highest_available_level_at_or_below_requested" -> "lấy cấp cao nhất không vượt cấp yêu cầu"
    "lowest_available_level_fallback" -> "lấy cấp thấp nhất làm dự phòng"
    else -> value
}

private fun linkedMechanicsDisplayLines(linksJson: String): List<String> {
    val root = runCatching { JSONObject(linksJson) }.getOrNull() ?: return emptyList()
    val output = mutableListOf<String>()

    fun appendEntry(entry: JSONObject, label: String, indent: String = "") {
        val name = entry.optString("name").ifBlank {
            entry.optString("field").ifBlank { entry.optString("source_field").ifBlank { "Không rõ" } }
        }
        val hasLevelMatch = entry.has("level_match")
        val levelMatch = entry.optBoolean("level_match", false)
        val status = mechanicsLinkStatus(
            resolved = entry.optBoolean("resolved", true),
            hasLevelMatch = hasLevelMatch,
            levelMatch = levelMatch
        )
        val metadata = buildList {
            entry.optString("field").takeIf { it.isNotBlank() }?.let { add("trường " + it) }
            entry.optString("level_mapping").takeIf { it.isNotBlank() }?.let {
                add("cách nối " + mechanicsLevelMappingLabel(it))
            }
            entry.optString("source_field").takeIf { it.isNotBlank() }?.let { add("nguồn " + it) }
            entry.optString("requested_level").takeIf { it.isNotBlank() }?.let { add("cấp yêu cầu " + it) }
            entry.optString("resolved_level").takeIf { it.isNotBlank() }?.let { add("cấp khớp " + it) }
            entry.optString("table").takeIf { it.isNotBlank() }?.let { add(it.substringAfterLast('/')) }
            if (entry.has("source_row")) add("dòng " + entry.optInt("source_row"))
        }
        output += indent + label + ": " + name + " • " + status +
            if (metadata.isNotEmpty()) " • " + metadata.joinToString(" • ") else ""

        fun appendObjectValues(title: String, value: JSONObject?) {
            if (value == null) return
            val keys = value.keys().asSequence().toList().sorted()
            keys.forEach { key ->
                val raw = value.opt(key)
                if (raw != null && raw != JSONObject.NULL) output += indent + "  " + title + key + ": " + raw
            }
        }
        appendObjectValues("Dữ liệu gốc ", entry.optJSONObject("data"))
        appendObjectValues("Giá trị suy dẫn ", entry.optJSONObject("derived"))
        val nested = entry.optJSONArray("projectiles")
        if (nested != null) {
            for (index in 0 until nested.length()) {
                nested.optJSONObject(index)?.let { appendEntry(it, "Đạn trong kỹ năng", indent + "  ") }
            }
        }
    }

    val sections = listOf(
        "projectiles" to "Đạn liên kết",
        "special_abilities" to "Kỹ năng liên kết",
        "summoned_units" to "Đơn vị triệu hồi",
        "spells" to "Thần chú liên kết",
        "modules" to "Module phòng thủ",
        "archetypes" to "Kiểu phòng thủ"
    )
    sections.forEach { (key, label) ->
        val entries = root.optJSONArray(key) ?: return@forEach
        for (index in 0 until entries.length()) {
            entries.optJSONObject(index)?.let { appendEntry(it, label) }
        }
    }
    root.optJSONObject("weapon")?.let { appendEntry(it, "Vũ khí liên kết") }
    val maxVisibleLines = 100
    return if (output.size > maxVisibleLines) {
        output.take(maxVisibleLines) + "… Còn ${output.size - maxVisibleLines} dòng liên kết khác."
    } else {
        output
    }
}

@Composable
internal fun SupercellMechanicsScreen() {
    val context = LocalContext.current
    var snapshot by remember { mutableStateOf<SupercellMechanicsSnapshot?>(null) }
    var loadError by remember { mutableStateOf<String?>(null) }
    var isLoading by remember { mutableStateOf(true) }
    var query by rememberSaveable { mutableStateOf("") }
    var selectedCategory by rememberSaveable { mutableStateOf("all") }
    var selectedRecord by remember { mutableStateOf<SupercellMechanicsRecord?>(null) }
    var results by remember { mutableStateOf<List<SupercellMechanicsRecord>>(emptyList()) }
    val categories = listOf(
        "all" to "TẤT CẢ",
        "buildings" to "CÔNG TRÌNH",
        "traps" to "BẪY",
        "weapons" to "VŨ KHÍ",
        "troops" to "QUÂN",
        "heroes" to "ANH HÙNG",
        "abilities" to "KỸ NĂNG",
        "projectiles" to "ĐẠN",
        "spells" to "THẦN CHÚ",
        "modules" to "MODULE",
        "modifiers" to "SỬA ĐỔI",
        "items" to "VẬT PHẨM",
        "other" to "KHÁC"
    )
    val localizedNames = remember(context) {
        runCatching {
            CocUpgradeCatalog.all(context).mapNotNull { (id, entry) ->
                entry.localizedName.takeIf { it.isNotBlank() }?.let { id.toString() to it }
            }.toMap()
        }.getOrDefault(emptyMap())
    }

    LaunchedEffect(Unit) {
        isLoading = true
        loadError = null
        runCatching {
            withContext(Dispatchers.IO) { SupercellMechanicsCatalog.load(context) }
        }.onSuccess {
            snapshot = it
        }.onFailure {
            loadError = it.message ?: "Không thể đọc dữ liệu cơ chế."
        }
        isLoading = false
    }

    LaunchedEffect(snapshot, query, selectedCategory, localizedNames) {
        val data = snapshot ?: return@LaunchedEffect
        delay(120)
        results = withContext(Dispatchers.Default) {
            SupercellMechanicsCatalog.search(data.records, query, selectedCategory, localizedNames)
        }
    }

    Column(
        modifier = Modifier.fillMaxSize().padding(horizontal = 10.dp, vertical = 8.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        Card(
            modifier = Modifier.fillMaxWidth(),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface)
        ) {
            Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(5.dp)) {
                Text(
                    "THÔNG SỐ CƠ CHẾ CHUYÊN SÂU",
                    color = MaterialTheme.colorScheme.primary,
                    fontSize = 13.sp,
                    fontWeight = FontWeight.Bold
                )
                Text(
                    snapshot?.let {
                        "Supercell CDN • ${it.version} • ${it.records.size} bản ghi • SHA1 ${it.fingerprint.take(12)}…"
                    } ?: "Đang nạp dữ liệu cấu hình chính thức…",
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    fontSize = 10.sp
                )
                Text(
                    "Giữ nguyên giá trị gốc từ CSV. Không tự suy diễn đơn vị hoặc trạng thái đang hoạt động trong trận.",
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    fontSize = 10.sp,
                    lineHeight = 15.sp
                )
            }
        }

        OutlinedTextField(
            value = query,
            onValueChange = { query = it },
            modifier = Modifier.fillMaxWidth(),
            singleLine = true,
            label = { Text("Tìm toàn bộ danh mục: tên, ID, trường hoặc giá trị", fontSize = 11.sp) },
            textStyle = MaterialTheme.typography.bodyMedium
        )

        Row(
            modifier = Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),
            horizontalArrangement = Arrangement.spacedBy(6.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            categories.forEach { (key, label) ->
                FilterChip(
                    selected = selectedCategory == key,
                    onClick = { selectedCategory = key },
                    label = { Text(label, fontSize = 9.sp, maxLines = 1) }
                )
            }
        }

        when {
            isLoading -> {
                Row(
                    modifier = Modifier.fillMaxWidth().padding(24.dp),
                    horizontalArrangement = Arrangement.Center,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    CircularProgressIndicator(Modifier.size(22.dp), strokeWidth = 2.dp)
                    Text("  Đang đọc dữ liệu…", fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
            }
            loadError != null -> {
                Card(colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.errorContainer)) {
                    Text(
                        loadError.orEmpty(),
                        modifier = Modifier.padding(12.dp),
                        color = MaterialTheme.colorScheme.onErrorContainer,
                        fontSize = 11.sp
                    )
                }
            }
            else -> {
                Text(
                    "KẾT QUẢ • ${results.size} mục khớp",
                    color = MaterialTheme.colorScheme.primary,
                    fontWeight = FontWeight.Bold,
                    fontSize = 10.sp
                )
                LazyColumn(
                    modifier = Modifier.weight(1f).fillMaxWidth(),
                    verticalArrangement = Arrangement.spacedBy(6.dp)
                ) {
                    items(results, key = { "${it.table}:${it.globalId}:${it.level}:${it.sourceRow}" }) { record ->
                        val displayName = mechanicDisplayName(record, localizedNames)
                        Card(
                            modifier = Modifier.fillMaxWidth(),
                            onClick = { selectedRecord = record },
                            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface)
                        ) {
                            Column(Modifier.padding(horizontal = 11.dp, vertical = 9.dp)) {
                                Row(verticalAlignment = Alignment.CenterVertically) {
                                    Text(
                                        displayName,
                                        modifier = Modifier.weight(1f),
                                        color = MaterialTheme.colorScheme.onSurface,
                                        fontWeight = FontWeight.Bold,
                                        fontSize = 12.sp,
                                        maxLines = 1,
                                        overflow = TextOverflow.Ellipsis
                                    )
                                    Text(
                                        "CẤP ${record.level.ifBlank { "—" }}",
                                        color = MaterialTheme.colorScheme.primary,
                                        fontSize = 9.sp,
                                        fontWeight = FontWeight.Bold
                                    )
                                }
                                Spacer(Modifier.height(3.dp))
                                Text(
                                    "${record.categoryLabel} • ${record.table.substringAfterLast('/')}",
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                    fontSize = 10.sp
                                )
                                Text(
                                    "ID ${record.globalId.ifBlank { "—" }} • ${record.fields.size} trường cơ chế",
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                    fontSize = 9.sp
                                )
                            }
                        }
                    }
                    if (results.isEmpty()) {
                        item {
                            Text(
                                "Không tìm thấy dữ liệu phù hợp.",
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                                fontSize = 11.sp,
                                modifier = Modifier.padding(12.dp)
                            )
                        }
                    }
                }
            }
        }
    }

    selectedRecord?.let { record ->
        val displayName = mechanicDisplayName(record, localizedNames)
        AlertDialog(
            onDismissRequest = { selectedRecord = null },
            title = {
                Column(verticalArrangement = Arrangement.spacedBy(3.dp)) {
                    Text(displayName, fontSize = 16.sp, fontWeight = FontWeight.Bold)
                    Text(
                        "${record.categoryLabel} • Cấp ${record.level.ifBlank { "—" }}",
                        fontSize = 10.sp,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
            },
            text = {
                Column(
                    modifier = Modifier.fillMaxWidth().heightIn(max = 420.dp).verticalScroll(rememberScrollState()),
                    verticalArrangement = Arrangement.spacedBy(7.dp)
                ) {
                    record.fields.toList()
                        .sortedWith(compareBy<Pair<String, String>> { mechanicFieldPriority(it.first) }.thenBy { it.first })
                        .forEach { (field, value) ->
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.spacedBy(10.dp),
                                verticalAlignment = Alignment.Top
                            ) {
                                Column(Modifier.weight(1f)) {
                                    Text(
                                        mechanicFieldLabel(field),
                                        color = MaterialTheme.colorScheme.onSurface,
                                        fontSize = 11.sp,
                                        fontWeight = FontWeight.Medium
                                    )
                                    if (mechanicFieldLabel(field) != field) {
                                        Text(field, color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 8.sp)
                                    }
                                    snapshot?.fieldMetadata?.get("${record.table}::$field")?.let { metadata ->
                                        Text(
                                            "${metadata.declaredType.ifBlank { "kiểu chưa khai báo" }} • ${metadata.category} • ${metadata.effectiveRecordCount} dòng",
                                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                                            fontSize = 8.sp
                                        )
                                    }
                                }
                                Text(
                                    value,
                                    color = MaterialTheme.colorScheme.primary,
                                    fontSize = 11.sp,
                                    fontWeight = FontWeight.Bold
                                )
                            }
                        }
                    if (record.derived.isNotEmpty()) {
                        Spacer(Modifier.height(4.dp))
                        Text(
                            "GIÁ TRỊ SUY DẪN • CÓ GIẢ ĐỊNH",
                            color = MaterialTheme.colorScheme.primary,
                            fontSize = 10.sp,
                            fontWeight = FontWeight.Bold
                        )
                        record.derived.toList()
                            .sortedWith(compareBy<Pair<String, String>> { if (it.first.contains("interval")) 0 else if (it.first.contains("per_hit")) 1 else 2 }.thenBy { it.first })
                            .forEach { (field, value) ->
                                Text(
                                    "${derivedMechanicLabel(field)}: $value",
                                    color = MaterialTheme.colorScheme.onSurface,
                                    fontSize = 10.sp
                                )
                            }
                    }
                    val linkedLines = remember(record.linksJson) { linkedMechanicsDisplayLines(record.linksJson) }
                    if (linkedLines.isNotEmpty()) {
                        Spacer(Modifier.height(4.dp))
                        Text(
                            "LIÊN KẾT CẤU HÌNH",
                            color = MaterialTheme.colorScheme.primary,
                            fontSize = 10.sp,
                            fontWeight = FontWeight.Bold
                        )
                        linkedLines.forEach { line ->
                            Text(line, color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 9.sp, lineHeight = 13.sp)
                        }
                    }
                    Spacer(Modifier.height(2.dp))
                    Text("GlobalID: ${record.globalId.ifBlank { "—" }}", fontSize = 9.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    Text("TID: ${record.tid.ifBlank { "—" }}", fontSize = 9.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    Text("Trường cấp: ${record.levelField.ifBlank { "—" }} • Dòng CSV: ${record.sourceRow}", fontSize = 9.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    Text("Nguồn: Supercell CDN • Phiên bản ${snapshot?.version ?: "19.32.5"}", fontSize = 9.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    Text("Giá trị hiển thị là dữ liệu cấu hình gốc; sự tồn tại của trường không chứng minh nó đang được bật trong mọi chế độ chơi.", fontSize = 9.sp, lineHeight = 14.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
            },
            confirmButton = { TextButton(onClick = { selectedRecord = null }) { Text("ĐÓNG") } }
        )
    }
}

private fun mechanicFieldPriority(field: String): Int = when (field) {
    "Hitpoints" -> 0
    "DPS", "AltDPS" -> 1
    "Damage", "AltDamage", "Damage2", "DamagePermilHp" -> 2
    "AttackSpeed", "AltAttackSpeed", "CoolDownOverride" -> 3
    "AttackRange", "AltAttackRange", "MinAttackRange", "DamageRadius" -> 4
    "Speed", "Projectile" -> 5
    else -> 10
}

private fun mechanicFieldLabel(field: String): String = when (field) {
    "Hitpoints" -> "Điểm máu"
    "DPS" -> "Sát thương mỗi giây"
    "AltDPS" -> "Sát thương mỗi giây (chế độ phụ)"
    "Damage" -> "Sát thương"
    "AltDamage" -> "Sát thương (chế độ phụ)"
    "Damage2" -> "Sát thương phụ"
    "Damage2Radius" -> "Bán kính sát thương phụ"
    "DamageRadius" -> "Bán kính sát thương"
    "DamagePermilHp" -> "Sát thương theo tỷ lệ máu"
    "AttackSpeed" -> "AttackSpeed – giá trị gốc"
    "AltAttackSpeed" -> "AltAttackSpeed – giá trị gốc"
    "CoolDownOverride" -> "Thời gian hồi – giá trị gốc"
    "NewTargetAttackDelay" -> "Độ trễ khi đổi mục tiêu – giá trị gốc"
    "TargetKilledCooldownTimer" -> "Thời gian hồi sau khi hạ mục tiêu – giá trị gốc"
    "AttackCount" -> "Số lần tấn công"
    "NumMultiTargets" -> "Số mục tiêu tối đa"
    "AltNumMultiTargets" -> "Số mục tiêu tối đa (chế độ phụ)"
    "MultiHitsTarget" -> "Số lần trúng trên một mục tiêu"
    "BurstCount" -> "Số phát trong loạt"
    "BurstDelay" -> "Khoảng cách giữa các phát – giá trị gốc"
    "ProjectileBounces" -> "Số lần đạn nảy"
    "FixedTravelTime" -> "Thời gian bay cố định – giá trị gốc"
    "MaxTravelTime" -> "Thời gian bay tối đa – giá trị gốc"
    "DamageDelay" -> "Độ trễ sát thương – giá trị gốc"
    "StopToTargetTime" -> "Thời gian dừng tới mục tiêu – giá trị gốc"
    "RetargetRadius" -> "Bán kính chọn lại mục tiêu – giá trị gốc"
    "RetargetTimer" -> "Thời gian chọn lại mục tiêu – giá trị gốc"
    "AttackRange" -> "Tầm tấn công – giá trị gốc"
    "AltAttackRange" -> "Tầm tấn công phụ – giá trị gốc"
    "MinAttackRange" -> "Tầm tấn công tối thiểu – giá trị gốc"
    "Speed" -> "Tốc độ nội bộ – giá trị gốc"
    "Projectile" -> "Loại đạn"
    "AirTargets" -> "Có thể đánh mục tiêu bay"
    "GroundTargets" -> "Có thể đánh mục tiêu mặt đất"
    "BurstCount" -> "Số phát trong loạt"
    "BurstDelay" -> "Khoảng cách giữa các phát – giá trị gốc"
    "ProjectileBounces" -> "Số lần đạn nảy"
    "SummonTroop" -> "Đơn vị được triệu hồi"
    "SummonTroopCount" -> "Số đơn vị triệu hồi"
    "StunTimeMS" -> "Thời gian choáng (ms)"
    "FreezeTimeMS" -> "Thời gian đóng băng (ms)"
    else -> field
}
