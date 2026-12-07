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
    val fields: Map<String, String>
) {
    val categoryKey: String
        get() = SupercellMechanicsCatalog.categoryForTable(table)

    val categoryLabel: String
        get() = SupercellMechanicsCatalog.categoryLabel(categoryKey)
}

internal data class SupercellMechanicsSnapshot(
    val version: String,
    val fingerprint: String,
    val source: String,
    val records: List<SupercellMechanicsRecord>
)

internal object SupercellMechanicsCatalog {
    private const val ASSET_DIRECTORY = "supercell-mechanics"
    private val PART_PATTERN = Regex("mechanics-v\\d+\\.\\d+\\.\\d+\\.part-\\d{2}\\.b64")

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
        val array = root.optJSONArray("records")
            ?: throw IOException("Gói dữ liệu cơ chế Supercell thiếu danh sách bản ghi.")
        val records = ArrayList<SupercellMechanicsRecord>(array.length())

        for (index in 0 until array.length()) {
            val row = array.optJSONObject(index) ?: continue
            val mechanics = row.optJSONObject("m") ?: JSONObject()
            val fields = buildMap {
                val keys = mechanics.keys()
                while (keys.hasNext()) {
                    val key = keys.next()
                    val value = mechanics.opt(key)
                    if (value != null && value != JSONObject.NULL) put(key, value.toString())
                }
            }
            if (fields.isEmpty()) continue
            records += SupercellMechanicsRecord(
                table = row.optString("t"),
                name = row.optString("n"),
                globalId = row.optString("g"),
                tid = row.optString("i"),
                levelField = row.optString("lf"),
                level = row.optString("l"),
                sourceRow = row.optInt("r", -1),
                fields = fields
            )
        }
        if (records.isEmpty()) throw IOException("Gói dữ liệu cơ chế Supercell không có bản ghi hợp lệ.")
        return SupercellMechanicsSnapshot(
            version = root.optString("version"),
            fingerprint = root.optString("fingerprint"),
            source = root.optString("source"),
            records = records
        )
    }

    fun categoryForTable(table: String): String {
        val name = table.substringAfterLast('/').removeSuffix(".csv")
        return when (name) {
            "buildings", "capital_buildings" -> "buildings"
            "characters", "capital_characters", "pets", "guardians", "squads", "capital_squads" -> "troops"
            "heroes" -> "heroes"
            "special_abilities" -> "abilities"
            "projectiles", "capital_projectiles" -> "projectiles"
            "spells", "capital_spells" -> "spells"
            else -> "other"
        }
    }

    fun categoryLabel(key: String): String = when (key) {
        "buildings" -> "Công trình"
        "troops" -> "Quân"
        "heroes" -> "Anh hùng"
        "abilities" -> "Kỹ năng"
        "projectiles" -> "Đạn"
        "spells" -> "Thần chú"
        else -> "Khác"
    }

    fun search(
        records: List<SupercellMechanicsRecord>,
        query: String,
        category: String,
        localizedNames: Map<String, String>,
        limit: Int = 100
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
            .take(limit.coerceIn(1, 200))
            .toList()
    }

    private fun normalize(value: String): String =
        Normalizer.normalize(value.lowercase(Locale.ROOT).replace('đ', 'd'), Normalizer.Form.NFD)
            .replace(Regex("\\p{M}+"), "")
            .replace(Regex("[^a-z0-9]+"), " ")
            .trim()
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
        "troops" to "QUÂN",
        "heroes" to "ANH HÙNG",
        "abilities" to "KỸ NĂNG",
        "projectiles" to "ĐẠN",
        "spells" to "THẦN CHÚ",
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
                    snapshot?.let { "Nguồn Supercell • Dữ liệu \${it.version} • \${it.records.size} bản ghi" }
                        ?: "Đang nạp dữ liệu cấu hình chính thức…",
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
            label = { Text("Tìm tên, mã ID, kỹ năng hoặc chỉ số", fontSize = 11.sp) },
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
                    "KẾT QUẢ • \${results.size} mục hiển thị (tối đa 100)",
                    color = MaterialTheme.colorScheme.primary,
                    fontWeight = FontWeight.Bold,
                    fontSize = 10.sp
                )
                LazyColumn(
                    modifier = Modifier.weight(1f).fillMaxWidth(),
                    verticalArrangement = Arrangement.spacedBy(6.dp)
                ) {
                    items(results, key = { "\${it.table}:\${it.globalId}:\${it.level}:\${it.sourceRow}" }) { record ->
                        val displayName = localizedNames[record.globalId]?.takeIf {
                            it.isNotBlank() && !it.equals(record.name, ignoreCase = true)
                        } ?: record.name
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
                                        "CẤP \${record.level.ifBlank { "—" }}",
                                        color = MaterialTheme.colorScheme.primary,
                                        fontSize = 9.sp,
                                        fontWeight = FontWeight.Bold
                                    )
                                }
                                Spacer(Modifier.height(3.dp))
                                Text(
                                    "\${record.categoryLabel} • \${record.table.substringAfterLast('/')}",
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                    fontSize = 10.sp
                                )
                                Text(
                                    "ID \${record.globalId.ifBlank { "—" }} • \${record.fields.size} trường cơ chế",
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
        val displayName = localizedNames[record.globalId]?.takeIf {
            it.isNotBlank() && !it.equals(record.name, ignoreCase = true)
        } ?: record.name
        AlertDialog(
            onDismissRequest = { selectedRecord = null },
            title = {
                Column(verticalArrangement = Arrangement.spacedBy(3.dp)) {
                    Text(displayName, fontSize = 16.sp, fontWeight = FontWeight.Bold)
                    Text(
                        "\${record.categoryLabel} • Cấp \${record.level.ifBlank { "—" }}",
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
                                }
                                Text(
                                    value,
                                    color = MaterialTheme.colorScheme.primary,
                                    fontSize = 11.sp,
                                    fontWeight = FontWeight.Bold
                                )
                            }
                        }
                    Spacer(Modifier.height(2.dp))
                    Text("GlobalID: \${record.globalId.ifBlank { "—" }}", fontSize = 9.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    Text("TID: \${record.tid.ifBlank { "—" }}", fontSize = 9.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    Text("Trường cấp: \${record.levelField.ifBlank { "—" }} • Dòng CSV: \${record.sourceRow}", fontSize = 9.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    Text("Nguồn: Supercell CDN • Phiên bản \${snapshot?.version ?: "19.32.5"}", fontSize = 9.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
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
    "DamageRadius" -> "Bán kính sát thương"
    "DamagePermilHp" -> "Sát thương theo tỷ lệ máu"
    "AttackSpeed" -> "AttackSpeed – giá trị gốc"
    "AltAttackSpeed" -> "AltAttackSpeed – giá trị gốc"
    "CoolDownOverride" -> "Thời gian hồi – giá trị gốc"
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
