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
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.FilterChip
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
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
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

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

        val token = CocCloudSessionStore.accessToken(context)
            ?: throw IllegalStateException("Phiên đăng nhập đã hết hạn. Hãy đăng nhập lại.")
        val connection = (URL(builder.build().toString()).openConnection() as HttpURLConnection).apply {
            requestMethod = "GET"
            instanceFollowRedirects = false
            connectTimeout = 15_000
            readTimeout = 25_000
            setRequestProperty("Accept", "application/json")
            setRequestProperty("User-Agent", "COC-LIO-Android/" + BuildConfig.VERSION_NAME)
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
                        403 -> "Tài khoản chưa được cấp quyền tra cứu hoặc chưa xác nhận điều khoản."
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

private data class CocLookupCommand(
    val resource: String,
    val params: Map<String, String>,
    val subject: String,
    val tag: String = "",
    val title: String
)

private data class CocLookupHistoryItem(
    val id: Long,
    val resource: String,
    val params: Map<String, String>,
    val subject: String,
    val tag: String,
    val title: String,
    val searchedAt: Long
) {
    fun command() = CocLookupCommand(resource, params, subject, tag, title)
}

private object CocLookupHistoryStore {
    private const val PREFS = "coc_lio_lookup_history"
    private const val LIMIT = 25

    private fun key(context: Context): String {
        val account = CocCloudSessionStore.cachedUserId(context)
            ?: CocCloudSessionStore.cachedEmail(context)
            ?: "no-account"
        return "history_" + account.hashCode().toUInt().toString(16)
    }

    fun list(context: Context): List<CocLookupHistoryItem> {
        val raw = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getString(key(context), null)
            ?: return emptyList()
        return runCatching {
            val array = JSONArray(raw)
            buildList {
                for (index in 0 until array.length()) {
                    val item = array.optJSONObject(index) ?: continue
                    val paramsObject = item.optJSONObject("params") ?: JSONObject()
                    val params = buildMap {
                        val iterator = paramsObject.keys()
                        while (iterator.hasNext()) {
                            val name = iterator.next()
                            put(name, paramsObject.optString(name))
                        }
                    }
                    add(
                        CocLookupHistoryItem(
                            id = item.optLong("id"),
                            resource = item.optString("resource"),
                            params = params,
                            subject = item.optString("subject"),
                            tag = item.optString("tag"),
                            title = item.optString("title"),
                            searchedAt = item.optLong("searchedAt")
                        )
                    )
                }
            }.sortedByDescending { it.searchedAt }.take(LIMIT)
        }.getOrDefault(emptyList())
    }

    fun add(context: Context, command: CocLookupCommand): List<CocLookupHistoryItem> {
        val now = System.currentTimeMillis()
        val params = JSONObject().apply { command.params.forEach { (key, value) -> put(key, value) } }
        val entry = JSONObject()
            .put("id", now)
            .put("resource", command.resource)
            .put("params", params)
            .put("subject", command.subject)
            .put("tag", command.tag)
            .put("title", command.title)
            .put("searchedAt", now)
        val array = JSONArray().put(entry)
        list(context).forEach { old ->
            if (old.resource != command.resource || old.tag != command.tag || old.params != command.params) {
                array.put(
                    JSONObject()
                        .put("id", old.id)
                        .put("resource", old.resource)
                        .put("params", JSONObject().apply { old.params.forEach { (key, value) -> put(key, value) } })
                        .put("subject", old.subject)
                        .put("tag", old.tag)
                        .put("title", old.title)
                        .put("searchedAt", old.searchedAt)
                )
            }
        }
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            .edit().putString(key(context), JSONArray((0 until minOf(array.length(), LIMIT)).map { array.get(it) }).toString()).apply()
        return list(context)
    }

    fun delete(context: Context, id: Long): List<CocLookupHistoryItem> {
        val remaining = list(context).filterNot { it.id == id }
        save(context, remaining)
        return remaining
    }

    fun clear(context: Context) {
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit().remove(key(context)).apply()
    }

    private fun save(context: Context, items: List<CocLookupHistoryItem>) {
        val array = JSONArray()
        items.take(LIMIT).forEach { item ->
            array.put(
                JSONObject()
                    .put("id", item.id)
                    .put("resource", item.resource)
                    .put("params", JSONObject().apply { item.params.forEach { (key, value) -> put(key, value) } })
                    .put("subject", item.subject)
                    .put("tag", item.tag)
                    .put("title", item.title)
                    .put("searchedAt", item.searchedAt)
            )
        }
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit().putString(key(context), array.toString()).apply()
    }
}

private fun cocFieldLabel(key: String): String = when (key) {
    "name" -> "Tên"
    "tag" -> "Mã tag"
    "townHallLevel" -> "Nhà chính"
    "townHallWeaponLevel" -> "Vũ khí Nhà chính"
    "builderHallLevel" -> "Nhà thợ xây"
    "expLevel" -> "Cấp kinh nghiệm"
    "trophies" -> "Cúp"
    "bestTrophies" -> "Cúp cao nhất"
    "versusTrophies" -> "Cúp Builder Base"
    "bestVersusTrophies" -> "Cúp Builder Base cao nhất"
    "warStars" -> "Sao chiến tranh"
    "attackWins" -> "Thắng tấn công"
    "defenseWins" -> "Thắng phòng thủ"
    "donations" -> "Quân đã cho"
    "donationsReceived" -> "Quân đã nhận"
    "clan" -> "Bang hội"
    "role" -> "Vai trò"
    "league" -> "League"
    "leagueTier" -> "Bậc League"
    "clanLevel" -> "Cấp bang hội"
    "members" -> "Thành viên"
    "clanPoints" -> "Điểm bang hội"
    "clanBuilderBasePoints" -> "Điểm Builder Base của hội"
    "capitalPoints" -> "Điểm Thủ đô"
    "capitalContributions" -> "Đóng góp Thủ đô"
    "warWins" -> "Trận thắng"
    "warLosses" -> "Trận thua"
    "warTies" -> "Trận hòa"
    "warFrequency" -> "Tần suất War"
    "isWarLogPublic" -> "War Log công khai"
    "requiredTrophies" -> "Cúp yêu cầu"
    "requiredTownhallLevel" -> "Nhà chính yêu cầu"
    "requiredBuilderBaseTrophies" -> "Cúp Builder Base yêu cầu"
    "type" -> "Loại hội"
    "description" -> "Mô tả"
    "location" -> "Địa điểm"
    "badgeUrls" -> "Huy hiệu"
    "level" -> "Cấp"
    "village" -> "Căn cứ"
    "heroEquipment" -> "Trang bị anh hùng"
    "equipment" -> "Trang bị"
    "heroes" -> "Anh hùng"
    "troops" -> "Quân đội"
    "spells" -> "Thần chú"
    "pets" -> "Thú cưng"
    "achievements" -> "Thành tựu"
    "labels" -> "Nhãn"
    "items" -> "Danh sách kết quả"
    "players" -> "Người chơi"
    "clans" -> "Bang hội"
    "attacks" -> "Lượt tấn công"
    "opponent" -> "Đối thủ"
    "teamSize" -> "Quy mô đội"
    "state" -> "Trạng thái"
    "startTime" -> "Bắt đầu"
    "endTime" -> "Kết thúc"
    "preparationStartTime" -> "Bắt đầu chuẩn bị"
    "warStartTime" -> "Bắt đầu chiến tranh"
    "destructionPercentage" -> "Phần trăm phá hủy"
    "stars" -> "Sao"
    "season" -> "Mùa"
    "seasonId" -> "Mã mùa"
    "leagueId" -> "Mã League"
    "id" -> "ID"
    "rank" -> "Thứ hạng"
    "previousRank" -> "Hạng trước"
    "countryCode" -> "Mã quốc gia"
    "isWarLogPublic" -> "War Log công khai"
    "raidWeekends" -> "Raid Weekend"
    "capitalLeague" -> "League Thủ đô"
    else -> key.replace(Regex("([a-z])([A-Z])"), "$1 $2")
        .replaceFirstChar { if (it.isLowerCase()) it.titlecase(Locale.getDefault()) else it.toString() }
}

private fun cocJsonScalar(value: Any?): String? = when (value) {
    null, JSONObject.NULL -> null
    is JSONObject, is JSONArray -> null
    is Boolean -> if (value) "Có" else "Không"
    else -> value.toString().takeIf { it.isNotBlank() && it != "null" }
}

@Composable
private fun CocJsonObjectCard(
    value: JSONObject,
    depth: Int = 0,
    compact: Boolean = false
) {
    val keys = value.keys().asSequence().toList()
    val nested = keys.filter { value.opt(it) is JSONObject || value.opt(it) is JSONArray }
    val scalar = keys.filter { value.opt(it) !is JSONObject && value.opt(it) !is JSONArray && !value.isNull(it) }
    val title = value.optString("name").ifBlank {
        value.optString("tag").ifBlank { value.optString("id") }
    }
    Card(
        modifier = Modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
    ) {
        Column(
            Modifier.padding(if (compact) 8.dp else 11.dp),
            verticalArrangement = Arrangement.spacedBy(6.dp)
        ) {
            if (title.isNotBlank()) {
                Text(title, fontWeight = FontWeight.Bold, fontSize = if (compact) 11.sp else 13.sp)
            }
            scalar.forEach { key ->
                val textValue = cocJsonScalar(value.opt(key)) ?: return@forEach
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.Top
                ) {
                    Text(cocFieldLabel(key), color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 10.sp, modifier = Modifier.weight(1f))
                    Text(textValue, fontWeight = FontWeight.SemiBold, fontSize = 10.sp, modifier = Modifier.weight(1.2f))
                }
            }
            if (depth < 3) {
                nested.forEach { key ->
                    val child = value.opt(key)
                    when (child) {
                        is JSONObject -> {
                            Text(cocFieldLabel(key), fontWeight = FontWeight.Bold, fontSize = 10.sp)
                            CocJsonObjectCard(child, depth + 1, compact = true)
                        }
                        is JSONArray -> CocJsonArraySection(cocFieldLabel(key), child, depth + 1)
                    }
                }
            } else if (nested.isNotEmpty()) {
                Text("Còn dữ liệu lồng nhau; mở dữ liệu API gốc để xem đầy đủ.", fontSize = 9.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
    }
}

@Composable
private fun CocJsonArraySection(label: String, values: JSONArray, depth: Int = 0) {
    if (values.length() == 0) return
    Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
        Text("$label · ${values.length()}", fontWeight = FontWeight.Bold, fontSize = 11.sp, color = MaterialTheme.colorScheme.primary)
        val visible = minOf(values.length(), 50)
        for (index in 0 until visible) {
            when (val item = values.opt(index)) {
                is JSONObject -> CocJsonObjectCard(item, depth + 1, compact = true)
                is JSONArray -> CocJsonArraySection("Mục ${index + 1}", item, depth + 1)
                else -> {
                    val text = cocJsonScalar(item) ?: continue
                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
                    ) {
                        Text(text, modifier = Modifier.padding(9.dp), fontSize = 10.sp)
                    }
                }
            }
        }
        if (values.length() > visible) {
            Text("Đã hiển thị $visible/${values.length()} mục. Dùng phân trang API nếu có trang tiếp theo.", fontSize = 9.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}

@Composable
private fun CocJsonDataView(data: Any?) {
    when (data) {
        is JSONObject -> CocJsonObjectCard(data)
        is JSONArray -> CocJsonArraySection("Kết quả", data)
        else -> Text(cocJsonScalar(data) ?: "API không trả về dữ liệu.")
    }
}

@Composable
private fun CocLookupAction(
    label: String,
    enabled: Boolean = true,
    onClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    OutlinedButton(
        onClick = onClick,
        enabled = enabled,
        modifier = modifier
    ) {
        Text(label, fontSize = 10.sp, maxLines = 2)
    }
}

@Composable
fun CocApiLookupScreen() {
    val context = androidx.compose.ui.platform.LocalContext.current
    val scope = rememberCoroutineScope()
    var selectedMode by rememberSaveable { mutableStateOf("player") }
    var activePanel by rememberSaveable { mutableStateOf("search") }
    var searchInput by rememberSaveable { mutableStateOf("") }
    var locationIdInput by rememberSaveable { mutableStateOf("") }
    var leagueIdInput by rememberSaveable { mutableStateOf("") }
    var seasonIdInput by rememberSaveable { mutableStateOf("") }
    var warTagInput by rememberSaveable { mutableStateOf("") }
    var minMembersInput by rememberSaveable { mutableStateOf("") }
    var maxMembersInput by rememberSaveable { mutableStateOf("") }
    var minClanLevelInput by rememberSaveable { mutableStateOf("") }
    var minClanPointsInput by rememberSaveable { mutableStateOf("") }
    var labelsInput by rememberSaveable { mutableStateOf("") }
    var warFrequency by rememberSaveable { mutableStateOf("") }
    var isLoading by remember { mutableStateOf(false) }
    var errorMessage by remember { mutableStateOf<String?>(null) }
    var feedbackMessage by remember { mutableStateOf<String?>(null) }
    var response by remember { mutableStateOf<JSONObject?>(null) }
    var currentCommand by remember { mutableStateOf<CocLookupCommand?>(null) }
    var showRaw by rememberSaveable { mutableStateOf(false) }
    var showClearHistoryDialog by remember { mutableStateOf(false) }
    var showMonitoringConsentDialog by remember { mutableStateOf(false) }
    var monitoringConsentGranted by remember { mutableStateOf(CocCloudSessionStore.cachedMonitoringConsentVersion(context) == 1L) }
    var serverTrackedTags by remember { mutableStateOf<Set<String>>(emptySet()) }
    var pendingClanToTrack by remember { mutableStateOf<Triple<String, String, JSONObject>?>(null) }
    var historyItems by remember { mutableStateOf(CocLookupHistoryStore.list(context)) }
    var trackedItems by remember { mutableStateOf(CocTrackedClanStore.list(context)) }

    LaunchedEffect(Unit) {
        monitoringConsentGranted = runCatching { CocCloudApi.hasMonitoringConsent(context) }.getOrDefault(false)
        if (monitoringConsentGranted) {
            serverTrackedTags = runCatching {
                val remote = CocCloudApi.listServerTrackedClans(context).optJSONArray("clans") ?: JSONArray()
                buildSet {
                    for (index in 0 until remote.length()) {
                        val tag = remote.optJSONObject(index)?.optString("tag").orEmpty()
                            .trim().removePrefix("#").uppercase()
                        if (tag.isNotBlank()) add("#" + tag)
                    }
                }
            }.getOrDefault(emptySet())
        }
    }

    fun reloadLocalLists() {
        historyItems = CocLookupHistoryStore.list(context)
        trackedItems = CocTrackedClanStore.list(context)
    }

    fun runLookup(command: CocLookupCommand, saveHistory: Boolean = true) {
        scope.launch {
            isLoading = true
            errorMessage = null
            feedbackMessage = null
            response = null
            currentCommand = command
            showRaw = false
            try {
                val result = CocLookupApi.lookup(context, command.resource, command.params)
                response = result
                if (saveHistory) {
                    historyItems = CocLookupHistoryStore.add(context, command)
                }
                activePanel = "search"
            } catch (error: Exception) {
                errorMessage = error.message ?: "Không thể hoàn tất tra cứu."
            } finally {
                isLoading = false
            }
        }
    }

    fun query(resource: String, params: Map<String, String> = emptyMap(), subject: String = "other", tag: String = "", title: String) {
        runLookup(CocLookupCommand(resource, params, subject, tag, title))
    }

    fun refreshTrackedClan(clan: CocTrackedClan) {
        scope.launch {
            if (isLoading) return@launch
            isLoading = true
            errorMessage = null
            feedbackMessage = null
            try {
                val queued = CocCloudApi.requestServerClanCheck(context, clan.tag)
                feedbackMessage = if (queued > 0) {
                    "Đã đưa ${clan.name} vào hàng đợi kiểm tra máy chủ. Cron sẽ xử lý ở lượt gần nhất."
                } else {
                    "Không tìm thấy ${clan.name} trong danh sách theo dõi trên máy chủ."
                }
            } catch (error: Exception) {
                errorMessage = error.message ?: "Không thể yêu cầu máy chủ kiểm tra bang hội."
            } finally {
                isLoading = false
            }
        }
    }

    fun refreshAllTracked() {
        scope.launch {
            if (isLoading) return@launch
            isLoading = true
            errorMessage = null
            feedbackMessage = null
            try {
                val queued = CocCloudApi.requestServerClanCheck(context)
                feedbackMessage = "Đã đưa $queued Clan đang theo dõi vào hàng đợi kiểm tra máy chủ."
            } catch (error: Exception) {
                errorMessage = error.message ?: "Không thể yêu cầu máy chủ kiểm tra."
            } finally {
                isLoading = false
            }
        }
    }

    fun refreshServerTrackingMetadata() {
        scope.launch {
            try {
                if (!CocCloudApi.hasMonitoringConsent(context)) return@launch
                val remote = CocCloudApi.listServerTrackedClans(context).optJSONArray("clans")
                    ?: JSONArray()
                val remoteTags = buildSet {
                    for (index in 0 until remote.length()) {
                        val item = remote.optJSONObject(index) ?: continue
                        val tag = item.optString("tag").trim().removePrefix("#").uppercase()
                        if (tag.isNotBlank()) add("#" + tag)
                    }
                }
                serverTrackedTags = remoteTags
                if (remoteTags.isNotEmpty()) {
                    CocTrackedClanStore.list(context)
                        .filterNot { remoteTags.contains(it.tag) }
                        .forEach { CocTrackedClanStore.remove(context, it.tag) }
                }
                for (index in 0 until remote.length()) {
                    val item = remote.optJSONObject(index) ?: continue
                    val tag = "#" + item.optString("tag").trim().removePrefix("#").uppercase()
                    if (tag == "#") continue
                    val name = item.optString("name").ifBlank { tag }
                    val lastCheckedAt = item.optLong("lastCheckedAt", 0L) * 1000L
                    if (CocTrackedClanStore.list(context).none { it.tag.equals(tag, ignoreCase = true) }) {
                        CocTrackedClanStore.add(
                            context,
                            tag,
                            name,
                            JSONObject().put("tag", tag).put("name", name)
                        )
                    }
                    CocTrackedClanStore.updateServerMetadata(context, tag, name, lastCheckedAt)
                }
                trackedItems = CocTrackedClanStore.list(context)
            } catch (error: Exception) {
                feedbackMessage = "Không đồng bộ được trạng thái theo dõi máy chủ: " +
                    (error.message ?: "Lỗi kết nối.")
            }
        }
    }

    LaunchedEffect(activePanel) {
        if (activePanel == "tracking") refreshServerTrackingMetadata()
    }

    val resultData = response?.opt("data")
    val resultObject = resultData as? JSONObject
    val paging = resultObject?.optJSONObject("paging")
    val cursors = paging?.optJSONObject("cursors")
    val nextCursor = cursors?.optString("after")?.takeIf { it.isNotBlank() && it != "null" }
    val previousCursor = cursors?.optString("before")?.takeIf { it.isNotBlank() && it != "null" }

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
            "Bộ công cụ tra cứu dùng proxy và khóa API riêng của COC-LIO; không sử dụng backend, khóa API hoặc dữ liệu của BOT Discord.",
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            fontSize = 10.sp
        )

        Row(horizontalArrangement = Arrangement.spacedBy(5.dp)) {
            FilterChip(selected = activePanel == "search", onClick = { activePanel = "search" }, label = { Text("Tra cứu", fontSize = 10.sp) })
            FilterChip(selected = activePanel == "history", onClick = { reloadLocalLists(); activePanel = "history" }, label = { Text("Lịch sử ${historyItems.size}", fontSize = 10.sp) })
            FilterChip(selected = activePanel == "tracking", onClick = { reloadLocalLists(); activePanel = "tracking" }, label = { Text("Theo dõi ${trackedItems.size}", fontSize = 10.sp) })
            FilterChip(selected = activePanel == "dashboard", onClick = { reloadLocalLists(); activePanel = "dashboard" }, label = { Text("Tổng quan", fontSize = 10.sp) })
        }

        if (activePanel == "search") {
            Row(horizontalArrangement = Arrangement.spacedBy(5.dp)) {
                FilterChip(selected = selectedMode == "player", onClick = { selectedMode = "player"; response = null }, label = { Text("Người chơi", fontSize = 10.sp) })
                FilterChip(selected = selectedMode == "clan", onClick = { selectedMode = "clan"; response = null }, label = { Text("Bang hội", fontSize = 10.sp) })
                FilterChip(selected = selectedMode == "clan_search", onClick = { selectedMode = "clan_search"; response = null }, label = { Text("Tìm hội", fontSize = 10.sp) })
            }

            OutlinedTextField(
                value = searchInput,
                onValueChange = { searchInput = it },
                modifier = Modifier.fillMaxWidth(),
                label = { Text(when (selectedMode) {
                    "player" -> "Player Tag"
                    "clan" -> "Clan Tag"
                    else -> "Tên bang hội (tối thiểu 3 ký tự)"
                }) },
                placeholder = { Text(when (selectedMode) { "player" -> "#PLAYER"; "clan" -> "#CLAN"; else -> "Tên bang hội" }) },
                singleLine = true
            )
            Button(
                onClick = {
                    val value = searchInput.trim()
                    when (selectedMode) {
                        "player" -> query("player", mapOf("tag" to value), "player", value, "Người chơi $value")
                        "clan" -> query("clan", mapOf("tag" to value), "clan", value, "Bang hội $value")
                        else -> query("clan_search", mapOf("name" to value), "search", "", "Tìm hội: $value")
                    }
                },
                enabled = !isLoading && if (selectedMode == "clan_search") {
                    searchInput.trim().length >= 3
                } else {
                    searchInput.trim().isNotEmpty()
                },
                modifier = Modifier.fillMaxWidth()
            ) {
                if (isLoading) {
                    CircularProgressIndicator(modifier = Modifier.size(16.dp), strokeWidth = 2.dp)
                    Spacer(Modifier.width(7.dp))
                }
                Text(if (isLoading) "ĐANG TRA CỨU..." else "TRA CỨU")
            }

            if (selectedMode == "clan_search") {
                Card(
                    modifier = Modifier.fillMaxWidth(),
                    colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
                ) {
                    Column(Modifier.padding(10.dp), verticalArrangement = Arrangement.spacedBy(7.dp)) {
                        Text("BỘ LỌC TÌM BANG HỘI", fontWeight = FontWeight.Bold, fontSize = 11.sp)
                        OutlinedTextField(
                            value = locationIdInput,
                            onValueChange = { locationIdInput = it.filter(Char::isDigit).take(12) },
                            modifier = Modifier.fillMaxWidth(),
                            label = { Text("Location ID (chọn từ danh sách địa điểm)") },
                            singleLine = true
                        )
                        CocLookupAction(
                            label = "LẤY DANH SÁCH ĐỊA ĐIỂM",
                            onClick = { query("locations", emptyMap(), title = "Danh sách địa điểm") },
                            modifier = Modifier.fillMaxWidth()
                        )
                        Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            OutlinedTextField(value = minMembersInput, onValueChange = { minMembersInput = it.filter(Char::isDigit).take(2) }, modifier = Modifier.weight(1f), label = { Text("Ít nhất thành viên") }, singleLine = true)
                            OutlinedTextField(value = maxMembersInput, onValueChange = { maxMembersInput = it.filter(Char::isDigit).take(2) }, modifier = Modifier.weight(1f), label = { Text("Nhiều nhất") }, singleLine = true)
                        }
                        Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            OutlinedTextField(value = minClanLevelInput, onValueChange = { minClanLevelInput = it.filter(Char::isDigit).take(3) }, modifier = Modifier.weight(1f), label = { Text("Cấp hội tối thiểu") }, singleLine = true)
                            OutlinedTextField(value = minClanPointsInput, onValueChange = { minClanPointsInput = it.filter(Char::isDigit).take(8) }, modifier = Modifier.weight(1f), label = { Text("Điểm hội tối thiểu") }, singleLine = true)
                        }
                        Text("TẦN SUẤT CHIẾN TRANH", fontWeight = FontWeight.Bold, fontSize = 10.sp)
                        Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                            listOf("" to "Bất kỳ", "always" to "Luôn", "moreThanOncePerWeek" to ">1/tuần").forEach { (value, label) ->
                                FilterChip(selected = warFrequency == value, onClick = { warFrequency = value }, label = { Text(label, fontSize = 9.sp) })
                            }
                        }
                        Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                            listOf("oncePerWeek" to "1/tuần", "lessThanOncePerWeek" to "<1/tuần", "never" to "Không").forEach { (value, label) ->
                                FilterChip(selected = warFrequency == value, onClick = { warFrequency = value }, label = { Text(label, fontSize = 9.sp) })
                            }
                        }
                        OutlinedTextField(value = labelsInput, onValueChange = { labelsInput = it.filter { ch -> ch.isDigit() || ch == ',' }.take(100) }, modifier = Modifier.fillMaxWidth(), label = { Text("ID nhãn hội, cách nhau bằng dấu phẩy") }, singleLine = true)
                        Button(
                            onClick = {
                                val params = buildMap {
                                    put("name", searchInput.trim())
                                    if (locationIdInput.isNotBlank()) put("locationId", locationIdInput)
                                    if (minMembersInput.isNotBlank()) put("minMembers", minMembersInput)
                                    if (maxMembersInput.isNotBlank()) put("maxMembers", maxMembersInput)
                                    if (minClanLevelInput.isNotBlank()) put("minClanLevel", minClanLevelInput)
                                    if (minClanPointsInput.isNotBlank()) put("minClanPoints", minClanPointsInput)
                                    if (warFrequency.isNotBlank()) put("warFrequency", warFrequency)
                                    if (labelsInput.isNotBlank()) put("labels", labelsInput)
                                }
                                query("clan_search", params, "search", "", "Tìm hội có bộ lọc: ${searchInput.trim()}")
                            },
                            enabled = !isLoading && searchInput.trim().length >= 3,
                            modifier = Modifier.fillMaxWidth()
                        ) { Text("TÌM THEO BỘ LỌC") }
                    }
                }
            }

            Card(
                modifier = Modifier.fillMaxWidth(),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
            ) {
                Column(Modifier.padding(10.dp), verticalArrangement = Arrangement.spacedBy(7.dp)) {
                    Text("HỘI & CHIẾN TRANH", fontWeight = FontWeight.Bold, fontSize = 11.sp)
                    Text("Nhập Clan Tag ở phía trên, sau đó mở từng dữ liệu chi tiết.", fontSize = 10.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    Row(horizontalArrangement = Arrangement.spacedBy(5.dp)) {
                        CocLookupAction("Danh sách địa điểm", onClick = { query("locations", title = "Địa điểm") }, modifier = Modifier.weight(1f))
                        CocLookupAction("League", onClick = { query("leagues", title = "Danh sách League") }, modifier = Modifier.weight(1f))
                        CocLookupAction("Gold Pass", onClick = { query("goldpass_current", title = "Gold Pass hiện tại") }, modifier = Modifier.weight(1f))
                    }
                    Text("BẢNG XẾP HẠNG", fontWeight = FontWeight.Bold, fontSize = 11.sp)
                    OutlinedTextField(value = locationIdInput, onValueChange = { locationIdInput = it.filter(Char::isDigit).take(12) }, modifier = Modifier.fillMaxWidth(), label = { Text("Location ID") }, singleLine = true)
                    val rankings = listOf(
                        "Người chơi Nhà chính" to "ranking_players",
                        "Bang hội Nhà chính" to "ranking_clans",
                        "Người chơi Builder Base" to "ranking_builder_players",
                        "Bang hội Builder Base" to "ranking_builder_clans",
                        "Clan Capital" to "ranking_capitals"
                    )
                    rankings.chunked(2).forEach { row ->
                        Row(horizontalArrangement = Arrangement.spacedBy(5.dp)) {
                            row.forEach { (label, resource) ->
                                CocLookupAction(label, enabled = !isLoading && locationIdInput.isNotBlank(), onClick = { query(resource, mapOf("locationId" to locationIdInput), "ranking", title = label) }, modifier = Modifier.weight(1f))
                            }
                            if (row.size == 1) Spacer(Modifier.weight(1f))
                        }
                    }
                    Text("LEAGUE & DỮ LIỆU", fontWeight = FontWeight.Bold, fontSize = 11.sp)
                    Row(horizontalArrangement = Arrangement.spacedBy(5.dp)) {
                        CocLookupAction("War League", onClick = { query("warleagues", title = "War League") }, modifier = Modifier.weight(1f))
                        CocLookupAction("Builder League", onClick = { query("builderbaseleagues", title = "Builder League") }, modifier = Modifier.weight(1f))
                        CocLookupAction("Capital League", onClick = { query("capitalleagues", title = "Capital League") }, modifier = Modifier.weight(1f))
                    }
                    Row(horizontalArrangement = Arrangement.spacedBy(5.dp)) {
                        CocLookupAction("League tiers", onClick = { query("league_tiers", title = "League tiers") }, modifier = Modifier.weight(1f))
                        CocLookupAction("Nhãn người chơi", onClick = { query("player_labels", title = "Nhãn người chơi") }, modifier = Modifier.weight(1f))
                        CocLookupAction("Nhãn bang hội", onClick = { query("clan_labels", title = "Nhãn bang hội") }, modifier = Modifier.weight(1f))
                    }
                    OutlinedTextField(value = leagueIdInput, onValueChange = { leagueIdInput = it.filter(Char::isDigit).take(7) }, modifier = Modifier.fillMaxWidth(), label = { Text("League ID") }, singleLine = true)
                    OutlinedTextField(value = seasonIdInput, onValueChange = { seasonIdInput = it.take(7) }, modifier = Modifier.fillMaxWidth(), label = { Text("Season ID (YYYY-MM)") }, singleLine = true)
                    Row(horizontalArrangement = Arrangement.spacedBy(5.dp)) {
                        CocLookupAction("Mùa League", enabled = !isLoading && leagueIdInput.isNotBlank(), onClick = { query("league_seasons", mapOf("leagueId" to leagueIdInput), "league", title = "Mùa League") }, modifier = Modifier.weight(1f))
                        CocLookupAction("BXH mùa", enabled = !isLoading && leagueIdInput.isNotBlank() && seasonIdInput.matches(Regex("\\d{4}-\\d{2}")), onClick = { query("league_season_rankings", mapOf("leagueId" to leagueIdInput, "seasonId" to seasonIdInput), "ranking", title = "Bảng xếp hạng mùa") }, modifier = Modifier.weight(1f))
                    }
                    OutlinedTextField(value = warTagInput, onValueChange = { warTagInput = it.uppercase().take(20) }, modifier = Modifier.fillMaxWidth(), label = { Text("War Tag") }, singleLine = true)
                    CocLookupAction("TRA CỨU TRẬN CWL", enabled = !isLoading && warTagInput.isNotBlank(), onClick = { query("cwl_war", mapOf("warTag" to warTagInput), "war", title = "Trận CWL") }, modifier = Modifier.fillMaxWidth())
                }
            }

            Text(
                "Chỉ tag, từ khóa và bộ lọc bạn chủ động nhập mới được gửi đến API. JSON làng và dữ liệu đã lưu không được gửi đi.",
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                fontSize = 9.sp
            )
        }

        if (activePanel == "history") {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.SpaceBetween, modifier = Modifier.fillMaxWidth()) {
                Text("LỊCH SỬ TRA CỨU", fontWeight = FontWeight.Bold, fontSize = 12.sp)
                TextButton(onClick = { showClearHistoryDialog = true }, enabled = historyItems.isNotEmpty()) { Text("Xóa tất cả", fontSize = 10.sp) }
            }
            Text("Lưu cục bộ trên thiết bị, tối đa 25 mục cho tài khoản đang đăng nhập. Không đồng bộ lên máy chủ.", fontSize = 9.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
            if (historyItems.isEmpty()) Text("Chưa có lịch sử tra cứu.", fontSize = 11.sp)
            historyItems.forEach { item ->
                Card(colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant), modifier = Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(9.dp), verticalArrangement = Arrangement.spacedBy(5.dp)) {
                        Text(item.title, fontWeight = FontWeight.Bold, fontSize = 11.sp)
                        Text(SimpleDateFormat("dd/MM/yyyy HH:mm", Locale.getDefault()).format(Date(item.searchedAt)), fontSize = 9.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            CocLookupAction("MỞ LẠI", onClick = { runLookup(item.command(), saveHistory = false) }, modifier = Modifier.weight(1f))
                            CocLookupAction("XÓA", onClick = { historyItems = CocLookupHistoryStore.delete(context, item.id) }, modifier = Modifier.weight(1f))
                        }
                    }
                }
            }
        }

        if (activePanel == "tracking") {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.SpaceBetween, modifier = Modifier.fillMaxWidth()) {
                Text("BANG HỘI ĐANG THEO DÕI", fontWeight = FontWeight.Bold, fontSize = 12.sp)
                TextButton(onClick = {
                    trackedItems = CocTrackedClanStore.list(context)
                    refreshAllTracked()
                }, enabled = !isLoading && serverTrackedTags.isNotEmpty()) { Text("Kiểm tra tất cả", fontSize = 9.sp) }
            }
            Text("Tối đa 10 Clan/tài khoản trên máy chủ. Worker kiểm tra khoảng mỗi phút và gửi FCM khi phát hiện thay đổi; API hoặc Android có thể làm chậm cập nhật.", fontSize = 9.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
            if (trackedItems.isEmpty()) Text("Chưa theo dõi hội nào. Mở hồ sơ bang hội rồi chọn Theo dõi.", fontSize = 11.sp)
            trackedItems.forEach { clan ->
                Card(colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant), modifier = Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(9.dp), verticalArrangement = Arrangement.spacedBy(5.dp)) {
                        Text(clan.name, fontWeight = FontWeight.Bold, fontSize = 12.sp)
                        Text(clan.tag, fontFamily = FontFamily.Monospace, fontSize = 9.sp)
                        Text(
                            if (serverTrackedTags.contains(clan.tag)) "Máy chủ đang theo dõi"
                            else "Dữ liệu cũ chỉ lưu trên thiết bị. Mở Hồ sơ để bật theo dõi máy chủ.",
                            fontSize = 9.sp,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                        Text(
                            if (serverTrackedTags.contains(clan.tag) && clan.lastCheckedAt > 0L) "Kiểm tra gần nhất: " + SimpleDateFormat("dd/MM HH:mm", Locale.getDefault()).format(Date(clan.lastCheckedAt)) else "Chưa kiểm tra",
                            fontSize = 9.sp,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                        Row(horizontalArrangement = Arrangement.spacedBy(5.dp)) {
                            CocLookupAction("Hồ sơ", onClick = { query("clan", mapOf("tag" to clan.tag), "clan", clan.tag, "Bang hội ${clan.name}") }, modifier = Modifier.weight(1f))
                            CocLookupAction("Kiểm tra", enabled = !isLoading && serverTrackedTags.contains(clan.tag), onClick = { refreshTrackedClan(clan) }, modifier = Modifier.weight(1f))
                            CocLookupAction("Bỏ theo dõi", onClick = {
                                scope.launch {
                                    try {
                                        if (serverTrackedTags.contains(clan.tag)) {
                                            CocCloudApi.removeTrackedClan(context, clan.tag)
                                        }
                                        CocTrackedClanStore.remove(context, clan.tag)
                                        serverTrackedTags = serverTrackedTags - clan.tag
                                        reloadLocalLists()
                                        if (trackedItems.isEmpty() && serverTrackedTags.isEmpty()) {
                                            runCatching { CocPushManager.unregisterCurrentToken(context) }
                                        }
                                        feedbackMessage = "Đã xóa mục theo dõi của ${clan.name}."
                                    } catch (error: Exception) {
                                        feedbackMessage = "Không thể tắt theo dõi máy chủ: " + (error.message ?: "Lỗi kết nối.")
                                    }
                                }
                            }, modifier = Modifier.weight(1f))
                        }
                    }
                }
            }
        }

        if (activePanel == "dashboard") {
            Text("TỔNG QUAN TRA CỨU", fontWeight = FontWeight.Bold, fontSize = 12.sp)
            Row(horizontalArrangement = Arrangement.spacedBy(7.dp)) {
                Card(modifier = Modifier.weight(1f), colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)) {
                    Column(Modifier.padding(10.dp)) {
                        Text("Lịch sử", fontSize = 9.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        Text(historyItems.size.toString(), fontSize = 20.sp, fontWeight = FontWeight.Black)
                    }
                }
                Card(modifier = Modifier.weight(1f), colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)) {
                    Column(Modifier.padding(10.dp)) {
                        Text("Hội theo dõi", fontSize = 9.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        Text(trackedItems.size.toString(), fontSize = 20.sp, fontWeight = FontWeight.Black)
                    }
                }
            }
            Text("Tra cứu gần đây", fontWeight = FontWeight.Bold, fontSize = 11.sp)
            historyItems.take(5).forEach { item ->
                CocLookupAction(item.title, onClick = { runLookup(item.command(), saveHistory = false) }, modifier = Modifier.fillMaxWidth())
            }
            Text("Danh sách hội đang theo dõi", fontWeight = FontWeight.Bold, fontSize = 11.sp)
            trackedItems.forEach { clan ->
                CocLookupAction("${clan.name} · ${clan.tag}", onClick = { query("clan", mapOf("tag" to clan.tag), "clan", clan.tag, "Bang hội ${clan.name}") }, modifier = Modifier.fillMaxWidth())
            }
        }

        if (errorMessage != null) {
            Card(colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.errorContainer), modifier = Modifier.fillMaxWidth()) {
                Text(errorMessage.orEmpty(), modifier = Modifier.padding(11.dp), color = MaterialTheme.colorScheme.onErrorContainer, fontSize = 11.sp)
            }
        }
        if (feedbackMessage != null) {
            Card(colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant), modifier = Modifier.fillMaxWidth()) {
                Text(feedbackMessage.orEmpty(), modifier = Modifier.padding(11.dp), fontSize = 10.sp)
            }
        }

        if (activePanel == "search" && response != null && currentCommand != null) {
            val command = currentCommand!!
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.SpaceBetween, modifier = Modifier.fillMaxWidth()) {
                Text(command.title.uppercase(Locale.getDefault()), color = MaterialTheme.colorScheme.primary, fontWeight = FontWeight.Bold, fontSize = 12.sp, modifier = Modifier.weight(1f))
                TextButton(onClick = { showRaw = !showRaw }) { Text(if (showRaw) "Ẩn JSON" else "JSON gốc", fontSize = 9.sp) }
            }

            if (command.subject == "clan" && resultObject != null) {
                val tag = resultObject.optString("tag").ifBlank { command.tag }
                val name = resultObject.optString("name").ifBlank { tag }
                val alreadyTracked = trackedItems.any { it.tag.equals(tag, ignoreCase = true) }
                val alreadyTrackedOnServer = serverTrackedTags.any { it.equals(tag, ignoreCase = true) }
                Text(
                    "Khi bật theo dõi máy chủ, Clan Tag, tên hội và dữ liệu Clan công khai sẽ được lưu trong COC-LIO để đối chiếu định kỳ. Mã thiết bị FCM được dùng để gửi thông báo đẩy. Không tải JSON làng lên máy chủ.",
                    fontSize = 9.sp,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
                Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    CocLookupAction(
                        when {
                            alreadyTrackedOnServer -> "ĐÃ THEO DÕI TRÊN MÁY CHỦ"
                            alreadyTracked -> "BẬT THEO DÕI MÁY CHỦ"
                            else -> "THEO DÕI HỘI"
                        },
                        enabled = tag.isNotBlank() && !alreadyTrackedOnServer && (alreadyTracked || trackedItems.size < 10),
                        onClick = {
                            scope.launch {
                                try {
                                    if (CocCloudApi.hasMonitoringConsent(context)) {
                                        CocCloudApi.addTrackedClan(context, tag, name)
                                        val saved = CocTrackedClanStore.add(context, tag, name, resultObject)
                                        serverTrackedTags = serverTrackedTags + ("#" + tag.trim().removePrefix("#").uppercase())
                                        reloadLocalLists()
                                        if (saved) {
                                            CocPushManager.ensureRegistered(context)
                                            feedbackMessage = "Đã bật theo dõi máy chủ cho $name. Máy chủ sẽ kiểm tra định kỳ và gửi thông báo đẩy khi phát hiện thay đổi."
                                        } else {
                                            feedbackMessage = "Danh sách trên thiết bị đã đạt giới hạn 10 bang hội."
                                        }
                                    } else {
                                        pendingClanToTrack = Triple(tag, name, JSONObject(resultObject.toString()))
                                        showMonitoringConsentDialog = true
                                    }
                                } catch (error: Exception) {
                                    feedbackMessage = "Chưa bật được theo dõi máy chủ: " + (error.message ?: "Lỗi kết nối.")
                                }
                            }
                        },
                        modifier = Modifier.weight(1f)
                    )
                    CocLookupAction("MỞ DANH SÁCH THEO DÕI", onClick = { reloadLocalLists(); activePanel = "tracking" }, modifier = Modifier.weight(1f))
                }
            }

            if (command.subject == "player") {
                Text("Hồ sơ người chơi bao gồm quân đội, anh hùng, thần chú, thú cưng, trang bị, thành tựu và thông tin căn cứ do API trả về.", fontSize = 9.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                Row(horizontalArrangement = Arrangement.spacedBy(5.dp)) {
                    CocLookupAction("Battle Log", onClick = { query("player_battlelog", mapOf("tag" to command.tag), "player_detail", command.tag, "Battle Log ${command.tag}") }, modifier = Modifier.weight(1f))
                    CocLookupAction("Lịch sử League", onClick = { query("player_leaguehistory", mapOf("tag" to command.tag), "player_detail", command.tag, "Lịch sử League ${command.tag}") }, modifier = Modifier.weight(1f))
                }
            }
            if (command.subject == "clan") {
                val actions = listOf(
                    "Thành viên" to "clan_members",
                    "War hiện tại" to "clan_currentwar",
                    "War Log" to "clan_warlog",
                    "Nhóm CWL" to "clan_cwl_group",
                    "Raid Weekend" to "clan_raid"
                )
                actions.chunked(3).forEach { row ->
                    Row(horizontalArrangement = Arrangement.spacedBy(5.dp)) {
                        row.forEach { (label, resource) ->
                            CocLookupAction(label, onClick = { query(resource, mapOf("tag" to command.tag), "clan_detail", command.tag, "$label ${command.tag}") }, modifier = Modifier.weight(1f))
                        }
                        if (row.size < 3) repeat(3 - row.size) { Spacer(Modifier.weight(1f)) }
                    }
                }
            }

            if (command.resource == "locations" && resultObject?.optJSONArray("items") != null) {
                Text("Chọn địa điểm để sử dụng cho bảng xếp hạng hoặc bộ lọc hội.", fontSize = 10.sp)
                val locations = resultObject.optJSONArray("items")!!
                for (index in 0 until minOf(locations.length(), 50)) {
                    val location = locations.optJSONObject(index) ?: continue
                    val id = location.opt("id")?.toString().orEmpty()
                    val name = location.optString("name").ifBlank { "Địa điểm" }
                    CocLookupAction("$name · ID $id", enabled = id.isNotBlank(), onClick = {
                        locationIdInput = id
                        feedbackMessage = "Đã chọn $name (ID $id)."
                    }, modifier = Modifier.fillMaxWidth())
                }
            }

            if (resultData != null) CocJsonDataView(resultData)
            else Text("API không trả về trường data.", fontSize = 10.sp)

            if (showRaw) {
                Card(colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant), modifier = Modifier.fillMaxWidth()) {
                    Text(
                        (resultData?.toString() ?: response.toString()).let { raw ->
                            if (raw.length > 80_000) raw.take(80_000) + "\n… Đã rút gọn nội dung hiển thị." else raw
                        },
                        modifier = Modifier.padding(10.dp),
                        fontFamily = FontFamily.Monospace,
                        fontSize = 8.sp,
                        lineHeight = 11.sp
                    )
                }
            }

            if (nextCursor != null || previousCursor != null) {
                Row(horizontalArrangement = Arrangement.spacedBy(7.dp)) {
                    CocLookupAction(
                        "TRANG TRƯỚC",
                        enabled = !isLoading && previousCursor != null,
                        onClick = {
                            val params = command.params.toMutableMap().apply {
                                remove("after")
                                put("before", previousCursor.orEmpty())
                            }
                            runLookup(command.copy(params = params), saveHistory = false)
                        },
                        modifier = Modifier.weight(1f)
                    )
                    CocLookupAction(
                        "TRANG SAU",
                        enabled = !isLoading && nextCursor != null,
                        onClick = {
                            val params = command.params.toMutableMap().apply {
                                remove("before")
                                put("after", nextCursor.orEmpty())
                            }
                            runLookup(command.copy(params = params), saveHistory = false)
                        },
                        modifier = Modifier.weight(1f)
                    )
                }
            }
        }

        Spacer(Modifier.height(14.dp))
    }

    if (showMonitoringConsentDialog && pendingClanToTrack != null) {
        AlertDialog(
            onDismissRequest = {
                showMonitoringConsentDialog = false
                pendingClanToTrack = null
            },
            title = { Text("Đồng ý theo dõi bang hội trên máy chủ?") },
            text = {
                Text(
                    "Khi bật theo dõi, COC-LIO lưu Clan Tag, hồ sơ bang hội công khai và danh sách thành viên công khai (Player Tag, tên, vai trò, cấp Nhà chính) trong Cloudflare D1 để máy chủ kiểm tra và so sánh định kỳ. Mã đăng ký FCM của thiết bị được lưu gắn với tài khoản để gửi thông báo đẩy. Không tải JSON làng hoặc thông tin đăng nhập trò chơi lên máy chủ. Bạn có thể bỏ theo dõi bất kỳ lúc nào."
                )
            },
            confirmButton = {
                TextButton(onClick = {
                    val pending = pendingClanToTrack
                    showMonitoringConsentDialog = false
                    pendingClanToTrack = null
                    if (pending != null) {
                        scope.launch {
                            try {
                                CocCloudApi.saveMonitoringConsent(context)
                                CocCloudApi.addTrackedClan(context, pending.first, pending.second)
                                val saved = CocTrackedClanStore.add(
                                    context,
                                    pending.first,
                                    pending.second,
                                    pending.third
                                )
                                reloadLocalLists()
                                serverTrackedTags = serverTrackedTags + ("#" + pending.first.trim().removePrefix("#").uppercase())
                                if (saved) {
                                    monitoringConsentGranted = true
                                    CocPushManager.ensureRegistered(context)
                                    feedbackMessage = "Đã đồng ý và bật theo dõi máy chủ cho ${pending.second}."
                                } else {
                                    feedbackMessage = "Danh sách theo dõi trên thiết bị đã đạt giới hạn 10 Clan."
                                }
                            } catch (error: Exception) {
                                feedbackMessage = "Không bật được theo dõi: " + (error.message ?: "Lỗi kết nối.")
                            }
                        }
                    }
                }) { Text("Đồng ý và bật theo dõi") }
            },
            dismissButton = {
                TextButton(onClick = {
                    showMonitoringConsentDialog = false
                    pendingClanToTrack = null
                }) { Text("Không đồng ý") }
            }
        )
    }

    if (showClearHistoryDialog) {
        AlertDialog(
            onDismissRequest = { showClearHistoryDialog = false },
            title = { Text("Xóa toàn bộ lịch sử?") },
            text = { Text("Lịch sử tra cứu cục bộ của tài khoản hiện tại sẽ bị xóa khỏi thiết bị.") },
            confirmButton = {
                TextButton(onClick = {
                    CocLookupHistoryStore.clear(context)
                    historyItems = emptyList()
                    showClearHistoryDialog = false
                }) { Text("Xóa") }
            },
            dismissButton = { TextButton(onClick = { showClearHistoryDialog = false }) { Text("Hủy") } }
        )
    }
}
