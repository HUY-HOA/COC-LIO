package com.coc.lio

import android.content.Context
import android.net.Uri
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.FilterChip
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONArray
import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.net.HttpURLConnection
import java.net.URL

internal object CocLookupApi {
    private const val BASE_URL = BuildConfig.COC_API_BASE_URL
    private const val MAX_RESPONSE_BYTES = 8 * 1024 * 1024

    suspend fun lookup(
        context: Context,
        resource: String,
        parameters: Map<String, String> = emptyMap()
    ): JSONObject = withContext(Dispatchers.IO) {
        require(resource.matches(Regex("[a-z_]{2,40}"))) {
            "Loại tra cứu không hợp lệ."
        }
        require(BASE_URL.startsWith("https://")) {
            "Máy chủ COC-LIO chưa được cấu hình HTTPS."
        }
        val builder = Uri.parse(BASE_URL.trimEnd('/') + "/api/coc/lookup")
            .buildUpon()
            .appendQueryParameter("type", resource)
        parameters.forEach { (key, value) ->
            if (value.isNotBlank()) builder.appendQueryParameter(key, value)
        }

        val connection = (URL(builder.build().toString()).openConnection() as HttpURLConnection).apply {
            requestMethod = "GET"
            instanceFollowRedirects = false
            connectTimeout = 15_000
            readTimeout = 25_000
            setRequestProperty("Accept", "application/json")
            setRequestProperty("User-Agent", "COC-LIO-Android/" + BuildConfig.VERSION_NAME)
            val token = CocCloudSessionStore.accessToken(context)
                ?: throw IllegalStateException("Phiên đăng nhập đã hết hạn. Hãy đăng nhập lại.")
            setRequestProperty("Authorization", "Bearer " + token)
        }

        try {
            val status = connection.responseCode
            val stream = if (status in 200..299) connection.inputStream else connection.errorStream
            val responseText = stream?.use { input ->
                val output = ByteArrayOutputStream()
                val buffer = ByteArray(8 * 1024)
                var total = 0
                while (true) {
                    val count = input.read(buffer)
                    if (count < 0) break
                    total += count
                    if (total > MAX_RESPONSE_BYTES) {
                        throw IllegalStateException("Dữ liệu tra cứu vượt quá giới hạn an toàn.")
                    }
                    output.write(buffer, 0, count)
                }
                output.toString(Charsets.UTF_8.name())
            }.orEmpty()

            val response = if (responseText.isBlank()) JSONObject() else {
                runCatching { JSONObject(responseText) }
                    .getOrElse { throw IllegalStateException("Máy chủ trả về dữ liệu tra cứu không hợp lệ.") }
            }
            if (status !in 200..299) {
                val message = response.optString("message").ifBlank {
                    when (status) {
                        401 -> "Phiên đăng nhập không hợp lệ. Hãy đăng nhập lại."
                        403 -> "Tài khoản chưa được cấp quyền tra cứu."
                        404 -> "Không tìm thấy dữ liệu công khai phù hợp."
                        429 -> "Bạn tra cứu quá nhanh. Hãy chờ một lúc rồi thử lại."
                        503 -> "API Clash of Clans chưa được cấu hình hoặc đang tạm thời không khả dụng."
                        else -> "Tra cứu thất bại (HTTP " + status + ")."
                    }
                }
                throw IllegalStateException(message)
            }
            response
        } finally {
            connection.disconnect()
        }
    }
}

@Composable
fun CocApiLookupScreen() {
    val context = androidx.compose.ui.platform.LocalContext.current
    val scope = rememberCoroutineScope()
    var selectedMode by rememberSaveable { mutableStateOf("player") }
    var searchInput by rememberSaveable { mutableStateOf("") }
    var locationIdInput by rememberSaveable { mutableStateOf("") }
    var leagueIdInput by rememberSaveable { mutableStateOf("") }
    var seasonIdInput by rememberSaveable { mutableStateOf("") }
    var warTagInput by rememberSaveable { mutableStateOf("") }
    var isLoading by remember { mutableStateOf(false) }
    var errorMessage by remember { mutableStateOf<String?>(null) }
    var response by remember { mutableStateOf<JSONObject?>(null) }
    var activeResource by remember { mutableStateOf("") }
    var activeSubject by remember { mutableStateOf("") }
    var activeTag by remember { mutableStateOf("") }
    var showRaw by rememberSaveable { mutableStateOf(false) }

    fun performLookup(resource: String, params: Map<String, String>, subject: String, tag: String = activeTag) {
        scope.launch {
            isLoading = true
            errorMessage = null
            response = null
            activeResource = resource
            activeSubject = subject
            activeTag = tag
            showRaw = false
            try {
                response = CocLookupApi.lookup(context, resource, params)
            } catch (error: Exception) {
                errorMessage = error.message ?: "Không thể hoàn tất tra cứu."
            } finally {
                isLoading = false
            }
        }
    }

    val data = response?.opt("data")
    val objectData = data as? JSONObject
    val arrayData = data as? JSONArray
    val clanItems = objectData?.optJSONArray("items")

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(horizontal = 14.dp, vertical = 12.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp)
    ) {
        Text(
            "TRA CỨU CLASH OF CLANS",
            color = MaterialTheme.colorScheme.primary,
            fontWeight = FontWeight.Black,
            fontSize = 16.sp
        )
        Text(
            "Tra cứu dữ liệu công khai qua API riêng của COC-LIO. Chức năng này hoạt động độc lập với BOT Discord.",
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            fontSize = 11.sp
        )

        Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            FilterChip(
                selected = selectedMode == "player",
                onClick = { selectedMode = "player"; response = null; errorMessage = null },
                label = { Text("Người chơi", fontSize = 11.sp) }
            )
            FilterChip(
                selected = selectedMode == "clan",
                onClick = { selectedMode = "clan"; response = null; errorMessage = null },
                label = { Text("Bang hội", fontSize = 11.sp) }
            )
            FilterChip(
                selected = selectedMode == "clan_search",
                onClick = { selectedMode = "clan_search"; response = null; errorMessage = null },
                label = { Text("Tìm hội", fontSize = 11.sp) }
            )
        }

        OutlinedTextField(
            value = searchInput,
            onValueChange = { searchInput = it },
            modifier = Modifier.fillMaxWidth(),
            label = {
                Text(
                    when (selectedMode) {
                        "player" -> "Player Tag"
                        "clan" -> "Clan Tag"
                        else -> "Tên bang hội (tối thiểu 3 ký tự)"
                    }
                )
            },
            placeholder = {
                Text(
                    when (selectedMode) {
                        "player" -> "#PLAYER"
                        "clan" -> "#CLAN"
                        else -> "Tên bang hội"
                    }
                )
            },
            singleLine = true
        )

        Button(
            onClick = {
                val value = searchInput.trim()
                if (selectedMode == "clan_search") {
                    performLookup("clan_search", mapOf("name" to value), "search", "")
                } else {
                    performLookup(selectedMode, mapOf("tag" to value), selectedMode, value)
                }
            },
            enabled = !isLoading && searchInput.trim().isNotEmpty(),
            modifier = Modifier.fillMaxWidth()
        ) {
            if (isLoading) {
                CircularProgressIndicator(modifier = Modifier.size(17.dp), strokeWidth = 2.dp)
                Spacer(Modifier.width(8.dp))
            }
            Text(if (isLoading) "ĐANG TRA CỨU..." else "TRA CỨU")
        }

        Text(
            "Chỉ gửi tag hoặc từ khóa bạn tự nhập khi nhấn Tra cứu. COC-LIO không tự lấy tag từ JSON đã lưu và không gửi tệp JSON làng lên máy chủ.",
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            fontSize = 10.sp,
            lineHeight = 14.sp
        )

        Card(
            modifier = Modifier.fillMaxWidth(),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
        ) {
            Column(
                Modifier.padding(10.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                Text("TRA CỨU NÂNG CAO", fontWeight = FontWeight.Bold, fontSize = 12.sp)
                OutlinedTextField(
                    value = locationIdInput,
                    onValueChange = { locationIdInput = it.filter(Char::isDigit).take(12) },
                    modifier = Modifier.fillMaxWidth(),
                    label = { Text("Location ID") },
                    singleLine = true
                )
                Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    OutlinedButton(
                        onClick = { performLookup("locations", emptyMap(), "other", "") },
                        enabled = !isLoading,
                        modifier = Modifier.weight(1f)
                    ) { Text("Danh sách địa điểm", fontSize = 10.sp) }
                    OutlinedButton(
                        onClick = {
                            performLookup("location", mapOf("locationId" to locationIdInput), "other", "")
                        },
                        enabled = !isLoading && locationIdInput.isNotBlank(),
                        modifier = Modifier.weight(1f)
                    ) { Text("Chi tiết địa điểm", fontSize = 10.sp) }
                }
                Text("BẢNG XẾP HẠNG", fontWeight = FontWeight.Bold, fontSize = 11.sp)
                val rankingActions = listOf(
                    "Người chơi nhà chính" to "ranking_players",
                    "Bang hội nhà chính" to "ranking_clans",
                    "Người chơi Builder Base" to "ranking_builder_players",
                    "Bang hội Builder Base" to "ranking_builder_clans",
                    "Clan Capital" to "ranking_capitals"
                )
                rankingActions.chunked(2).forEach { group ->
                    Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                        group.forEach { (label, resource) ->
                            OutlinedButton(
                                onClick = {
                                    performLookup(resource, mapOf("locationId" to locationIdInput), "other", "")
                                },
                                enabled = !isLoading && locationIdInput.isNotBlank(),
                                modifier = Modifier.weight(1f)
                            ) { Text(label, fontSize = 9.sp, maxLines = 2) }
                        }
                        if (group.size == 1) Spacer(Modifier.weight(1f))
                    }
                }
                Text("LEAGUE VÀ GOLD PASS", fontWeight = FontWeight.Bold, fontSize = 11.sp)
                Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    OutlinedButton(
                        onClick = { performLookup("leagues", emptyMap(), "other", "") },
                        enabled = !isLoading,
                        modifier = Modifier.weight(1f)
                    ) { Text("League", fontSize = 10.sp) }
                    OutlinedButton(
                        onClick = { performLookup("league_tiers", emptyMap(), "other", "") },
                        enabled = !isLoading,
                        modifier = Modifier.weight(1f)
                    ) { Text("League tiers", fontSize = 10.sp) }
                    OutlinedButton(
                        onClick = { performLookup("goldpass_current", emptyMap(), "other", "") },
                        enabled = !isLoading,
                        modifier = Modifier.weight(1f)
                    ) { Text("Gold Pass", fontSize = 10.sp) }
                }
                Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    OutlinedButton(
                        onClick = { performLookup("warleagues", emptyMap(), "other", "") },
                        enabled = !isLoading,
                        modifier = Modifier.weight(1f)
                    ) { Text("War League", fontSize = 10.sp) }
                    OutlinedButton(
                        onClick = { performLookup("builderbaseleagues", emptyMap(), "other", "") },
                        enabled = !isLoading,
                        modifier = Modifier.weight(1f)
                    ) { Text("Builder League", fontSize = 10.sp) }
                    OutlinedButton(
                        onClick = { performLookup("capitalleagues", emptyMap(), "other", "") },
                        enabled = !isLoading,
                        modifier = Modifier.weight(1f)
                    ) { Text("Capital League", fontSize = 10.sp) }
                }
                OutlinedTextField(
                    value = leagueIdInput,
                    onValueChange = { leagueIdInput = it.filter(Char::isDigit).take(7) },
                    modifier = Modifier.fillMaxWidth(),
                    label = { Text("League ID") },
                    singleLine = true
                )
                Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    OutlinedButton(
                        onClick = { performLookup("league_seasons", mapOf("leagueId" to leagueIdInput), "other", "") },
                        enabled = !isLoading && leagueIdInput.isNotBlank(),
                        modifier = Modifier.weight(1f)
                    ) { Text("Mùa League", fontSize = 10.sp) }
                    OutlinedButton(
                        onClick = {
                            performLookup(
                                "league_season_rankings",
                                mapOf("leagueId" to leagueIdInput, "seasonId" to seasonIdInput),
                                "other",
                                ""
                            )
                        },
                        enabled = !isLoading && leagueIdInput.isNotBlank() && seasonIdInput.matches(Regex("\\d{4}-\\d{2}")),
                        modifier = Modifier.weight(1f)
                    ) { Text("BXH mùa", fontSize = 10.sp) }
                }
                OutlinedTextField(
                    value = seasonIdInput,
                    onValueChange = { seasonIdInput = it.take(7) },
                    modifier = Modifier.fillMaxWidth(),
                    label = { Text("Season ID (YYYY-MM)") },
                    singleLine = true
                )
                OutlinedTextField(
                    value = warTagInput,
                    onValueChange = { warTagInput = it.uppercase().take(20) },
                    modifier = Modifier.fillMaxWidth(),
                    label = { Text("War Tag") },
                    singleLine = true
                )
                OutlinedButton(
                    onClick = { performLookup("cwl_war", mapOf("warTag" to warTagInput), "other", "") },
                    enabled = !isLoading && warTagInput.isNotBlank(),
                    modifier = Modifier.fillMaxWidth()
                ) { Text("TRA CỨU TRẬN CWL") }
                Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    OutlinedButton(
                        onClick = { performLookup("clan_labels", emptyMap(), "other", "") },
                        enabled = !isLoading,
                        modifier = Modifier.weight(1f)
                    ) { Text("Nhãn bang hội", fontSize = 10.sp) }
                    OutlinedButton(
                        onClick = { performLookup("player_labels", emptyMap(), "other", "") },
                        enabled = !isLoading,
                        modifier = Modifier.weight(1f)
                    ) { Text("Nhãn người chơi", fontSize = 10.sp) }
                }
            }
        }

        errorMessage?.let { message ->
            Card(
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.errorContainer),
                modifier = Modifier.fillMaxWidth()
            ) {
                Text(
                    message,
                    modifier = Modifier.padding(12.dp),
                    color = MaterialTheme.colorScheme.onErrorContainer,
                    fontSize = 12.sp
                )
            }
        }

        if (response != null) {
            Text(
                when (activeResource) {
                    "player" -> "HỒ SƠ NGƯỜI CHƠI"
                    "clan", "clan_search" -> "THÔNG TIN BANG HỘI"
                    "player_battlelog" -> "NHẬT KÝ GIAO TRANH"
                    "player_leaguehistory" -> "LỊCH SỬ LEAGUE"
                    "clan_members" -> "THÀNH VIÊN BANG HỘI"
                    "clan_currentwar" -> "CHIẾN TRANH HIỆN TẠI"
                    "clan_warlog" -> "LỊCH SỬ CHIẾN TRANH"
                    "clan_cwl_group" -> "NHÓM CWL"
                    "clan_raid" -> "RAID WEEKEND"
                    "cwl_war" -> "TRẬN CWL"
                    else -> "KẾT QUẢ API"
                },
                color = MaterialTheme.colorScheme.primary,
                fontWeight = FontWeight.Bold,
                fontSize = 13.sp
            )

            if (activeResource == "locations" && objectData?.optJSONArray("items") != null) {
                val locations = objectData.optJSONArray("items")!!
                Text("Chọn một địa điểm để dùng cho bảng xếp hạng:", fontSize = 11.sp)
                for (index in 0 until locations.length()) {
                    val item = locations.optJSONObject(index) ?: continue
                    val id = item.opt("id")?.toString().orEmpty()
                    val name = item.optString("name").ifBlank { "Địa điểm" }
                    OutlinedButton(
                        onClick = {
                            locationIdInput = id
                            errorMessage = null
                        },
                        enabled = id.isNotBlank(),
                        modifier = Modifier.fillMaxWidth()
                    ) { Text("$name  •  ID $id", fontSize = 10.sp) }
                }
            }

            if (activeResource == "clan_search" && clanItems != null) {
                if (clanItems.length() == 0) {
                    Text("Không tìm thấy bang hội phù hợp.", fontSize = 12.sp)
                } else {
                    for (index in 0 until clanItems.length()) {
                        val item = clanItems.optJSONObject(index) ?: continue
                        val clanName = item.optString("name").ifBlank { "Bang hội" }
                        val clanTag = item.optString("tag")
                        Card(
                            modifier = Modifier.fillMaxWidth(),
                            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
                        ) {
                            Column(Modifier.padding(10.dp)) {
                                Text(clanName, fontWeight = FontWeight.Bold, fontSize = 13.sp)
                                Text(
                                    listOf(
                                        clanTag,
                                        item.optString("clanLevel").takeIf { it.isNotBlank() }?.let { "Cấp $it" },
                                        item.optString("members").takeIf { it.isNotBlank() }?.let { "$it thành viên" }
                                    ).filterNotNull().filter { it.isNotBlank() }.joinToString("  •  "),
                                    fontSize = 10.sp,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                                OutlinedButton(
                                    onClick = {
                                        searchInput = clanTag
                                        performLookup("clan", mapOf("tag" to clanTag), "clan", clanTag)
                                    },
                                    enabled = clanTag.isNotBlank()
                                ) { Text("MỞ HỒ SƠ", fontSize = 10.sp) }
                            }
                        }
                    }
                }
            } else if (objectData != null) {
                val fields = when (activeSubject) {
                    "player" -> listOf(
                        "name" to "Tên",
                        "tag" to "Player Tag",
                        "townHallLevel" to "Nhà chính",
                        "townHallWeaponLevel" to "Vũ khí Nhà chính",
                        "expLevel" to "Cấp kinh nghiệm",
                        "trophies" to "Cúp",
                        "bestTrophies" to "Cúp cao nhất",
                        "warStars" to "Sao chiến tranh",
                        "attackWins" to "Thắng tấn công",
                        "defenseWins" to "Thắng phòng thủ",
                        "donations" to "Quân đã cho",
                        "donationsReceived" to "Quân đã nhận"
                    )
                    "clan" -> listOf(
                        "name" to "Tên bang hội",
                        "tag" to "Clan Tag",
                        "clanLevel" to "Cấp bang hội",
                        "members" to "Thành viên",
                        "clanPoints" to "Điểm bang hội",
                        "warWins" to "Thắng chiến tranh",
                        "warLosses" to "Thua chiến tranh",
                        "warTies" to "Hòa chiến tranh",
                        "warFrequency" to "Tần suất chiến tranh",
                        "type" to "Loại bang hội",
                        "isWarLogPublic" to "War Log công khai"
                    )
                    else -> emptyList()
                }
                val visibleFields = fields.mapNotNull { (key, label) ->
                    if (!objectData.has(key) || objectData.isNull(key)) null
                    else {
                        val value = objectData.opt(key)?.toString()?.takeIf { it.isNotBlank() && it != "null" } ?: return@mapNotNull null
                        label to value
                    }
                }
                if (visibleFields.isNotEmpty()) {
                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
                    ) {
                        Column(
                            Modifier.padding(12.dp),
                            verticalArrangement = Arrangement.spacedBy(7.dp)
                        ) {
                            visibleFields.forEach { (label, value) ->
                                Row(
                                    modifier = Modifier.fillMaxWidth(),
                                    horizontalArrangement = Arrangement.SpaceBetween,
                                    verticalAlignment = Alignment.Top
                                ) {
                                    Text(label, color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 11.sp)
                                    Text(value, fontWeight = FontWeight.SemiBold, fontSize = 11.sp)
                                }
                            }
                        }
                    }
                }
            }

            val detailActions = when (activeSubject) {
                "player" -> listOf(
                    Triple("Battle Log", "player_battlelog", "player"),
                    Triple("Lịch sử League", "player_leaguehistory", "player")
                )
                "clan" -> listOf(
                    Triple("Thành viên", "clan_members", "clan"),
                    Triple("War hiện tại", "clan_currentwar", "clan"),
                    Triple("War Log", "clan_warlog", "clan"),
                    Triple("CWL", "clan_cwl_group", "clan"),
                    Triple("Raid Weekend", "clan_raid", "clan")
                )
                else -> emptyList()
            }
            if (detailActions.isNotEmpty()) {
                Text("DỮ LIỆU CHI TIẾT", fontWeight = FontWeight.Bold, fontSize = 11.sp)
                detailActions.chunked(2).forEach { group ->
                    Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                        group.forEach { (label, resource, subject) ->
                            OutlinedButton(
                                onClick = {
                                    performLookup(resource, mapOf("tag" to activeTag), subject, activeTag)
                                },
                                enabled = !isLoading,
                                modifier = Modifier.weight(1f)
                            ) {
                                Text(label, fontSize = 10.sp, maxLines = 1)
                            }
                        }
                        if (group.size == 1) Spacer(Modifier.weight(1f))
                    }
                }
            }

            OutlinedButton(
                onClick = { showRaw = !showRaw },
                modifier = Modifier.fillMaxWidth()
            ) { Text(if (showRaw) "ẨN DỮ LIỆU API GỐC" else "XEM TOÀN BỘ DỮ LIỆU API") }

            if (showRaw) {
                Card(
                    modifier = Modifier.fillMaxWidth(),
                    colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
                ) {
                    Text(
                        (data?.toString() ?: response?.toString() ?: "").let { raw ->
                            if (raw.length > 80_000) raw.take(80_000) + "\n… Đã rút gọn nội dung hiển thị."
                            else raw
                        },
                        modifier = Modifier.padding(10.dp),
                        fontFamily = FontFamily.Monospace,
                        fontSize = 9.sp,
                        lineHeight = 12.sp
                    )
                }
            }
        }
        Spacer(Modifier.height(12.dp))
    }
}
