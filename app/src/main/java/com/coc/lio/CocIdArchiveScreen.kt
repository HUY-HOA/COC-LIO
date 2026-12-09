package com.coc.lio

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.FilterChip
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.coc.lio.data.CocIdArchiveClient
import kotlinx.coroutines.launch

@Composable
internal fun CocIdArchiveScreen(
    modifier: Modifier = Modifier
) {
    val scope = rememberCoroutineScope()
    var queryType by rememberSaveable { mutableStateOf("global_id") }
    var query by rememberSaveable { mutableStateOf("") }
    var loading by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf<String?>(null) }
    var result by remember { mutableStateOf<CocIdArchiveClient.Lookup?>(null) }

    fun submitLookup() {
        val value = query.trim()
        if (value.isEmpty() || loading) return
        scope.launch {
            loading = true
            error = null
            result = null
            try {
                result = when (queryType) {
                    "global_id" -> CocIdArchiveClient.lookupGlobalId(value)
                    "short_id" -> CocIdArchiveClient.lookupShortId(value)
                    "uuid" -> CocIdArchiveClient.lookupUuid(value)
                    else -> CocIdArchiveClient.lookupAssetPath(value)
                }
                if (result?.entities.isNullOrEmpty() && result?.assets.isNullOrEmpty()) {
                    error = "Không tìm thấy ID hoặc tài nguyên khớp chính xác trong catalog APK này."
                }
            } catch (exception: Exception) {
                error = exception.message ?: "Không thể truy vấn kho ID. Hãy kiểm tra kết nối mạng và thử lại."
            } finally {
                loading = false
            }
        }
    }

    Column(
        modifier = modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(horizontal = 16.dp, vertical = 14.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        Text(
            text = "KHO ID CLASH OF CLANS",
            style = MaterialTheme.typography.titleLarge,
            fontWeight = FontWeight.Bold
        )
        Text(
            text = "Tra cứu GlobalID, ShortID, UUID và đường dẫn asset từ catalog được trích xuất từ APK.",
            style = MaterialTheme.typography.bodyMedium,
            color = MaterialTheme.colorScheme.onSurfaceVariant
        )

        Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            FilterChip(
                selected = queryType == "global_id",
                onClick = { queryType = "global_id"; result = null; error = null },
                label = { Text("GlobalID") }
            )
            FilterChip(
                selected = queryType == "short_id",
                onClick = { queryType = "short_id"; result = null; error = null },
                label = { Text("ShortID") }
            )
        }
        Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            FilterChip(
                selected = queryType == "uuid",
                onClick = { queryType = "uuid"; result = null; error = null },
                label = { Text("UUID") }
            )
            FilterChip(
                selected = queryType == "path",
                onClick = { queryType = "path"; result = null; error = null },
                label = { Text("Đường dẫn") }
            )
        }

        OutlinedTextField(
            value = query,
            onValueChange = { query = it },
            modifier = Modifier.fillMaxWidth(),
            singleLine = true,
            label = {
                Text(
                    when (queryType) {
                        "global_id" -> "Nhập GlobalID"
                        "short_id" -> "Nhập ShortID"
                        "uuid" -> "Nhập UUID"
                        else -> "Nhập đường dẫn asset"
                    }
                )
            },
            placeholder = {
                Text(
                    when (queryType) {
                        "global_id" -> "Ví dụ: 1000000"
                        "short_id" -> "Mã ShortID trong assets.scdb"
                        "uuid" -> "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
                        else -> "sc/buildings.sc"
                    }
                )
            }
        )

        Button(
            onClick = { submitLookup() },
            enabled = query.isNotBlank() && !loading,
            modifier = Modifier.fillMaxWidth()
        ) {
            if (loading) {
                CircularProgressIndicator(
                    modifier = Modifier.height(18.dp),
                    strokeWidth = 2.dp
                )
                Spacer(Modifier.width(8.dp))
                Text("ĐANG TRA CỨU...")
            } else {
                Text("TRA CỨU KHO ID")
            }
        }

        Card(
            colors = CardDefaults.cardColors(
                containerColor = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.55f)
            ),
            modifier = Modifier.fillMaxWidth()
        ) {
            Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                Text("Nguồn: catalog APK mới nhất của kho COC-LIO", fontWeight = FontWeight.SemiBold)
                Text(
                    "Tab này trả về ID, tên nội bộ, bảng/dòng nguồn, export name, trạng thái ánh xạ và vị trí lưu tệp. Nó không tải hoặc hiển thị artwork APK.",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            }
        }

        error?.let {
            Text(
                text = it,
                color = MaterialTheme.colorScheme.error,
                style = MaterialTheme.typography.bodyMedium
            )
        }

        result?.let { data ->
            Spacer(Modifier.height(2.dp))
            Text(
                "KẾT QUẢ · GAME DATA  " + data.gameDataVersion,
                fontWeight = FontWeight.Bold,
                style = MaterialTheme.typography.titleMedium
            )
            Text(
                "Loại: " + data.queryType + " · Giá trị: " + data.queryValue,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                fontSize = 12.sp
            )
            if (data.queryType == "global_id") {
                Text(
                    "Tham chiếu khớp: " + data.matchedReferenceCount +
                        " · Chưa khớp: " + data.unresolvedReferenceCount,
                    style = MaterialTheme.typography.bodySmall
                )
            }

            if (data.entities.isNotEmpty()) {
                Text("ĐỐI TƯỢNG GAME", fontWeight = FontWeight.Bold)
                data.entities.take(30).forEach { entity ->
                    Card(modifier = Modifier.fillMaxWidth()) {
                        Column(
                            Modifier.padding(12.dp),
                            verticalArrangement = Arrangement.spacedBy(4.dp)
                        ) {
                            Text(entity.name ?: "Không có tên nội bộ", fontWeight = FontWeight.SemiBold)
                            Text("GlobalID: " + entity.globalId)
                            Text("Bảng: " + (entity.table ?: "—") + " · Dòng: " + (entity.sourceRowIndex?.toString() ?: "—"))
                            entity.textId?.let { Text("TID: " + it, fontSize = 12.sp) }
                            entity.references.take(12).forEach { ref ->
                                val target = ref.exportName ?: ref.containerReference ?: ref.value ?: "—"
                                Text(
                                    ref.field + ": " + target + " · " +
                                        if (ref.status == "matched") "Đã ánh xạ" else "Chưa khớp",
                                    fontSize = 12.sp,
                                    color = if (ref.status == "matched") {
                                        MaterialTheme.colorScheme.onSurface
                                    } else {
                                        MaterialTheme.colorScheme.error
                                    }
                                )
                            }
                            if (entity.references.size > 12) {
                                Text(
                                    "Còn " + (entity.references.size - 12) + " tham chiếu khác.",
                                    fontSize = 11.sp,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                            }
                        }
                    }
                }
                if (data.entities.size > 30) {
                    Text("Chỉ hiển thị 30 dòng nguồn đầu tiên trong màn hình này.")
                }
            }

            if (data.assets.isNotEmpty()) {
                Text("TÀI NGUYÊN ĐƯỢC ÁNH XẠ", fontWeight = FontWeight.Bold)
                data.assets.forEach { asset ->
                    Card(modifier = Modifier.fillMaxWidth()) {
                        Column(
                            Modifier.padding(12.dp),
                            verticalArrangement = Arrangement.spacedBy(3.dp)
                        ) {
                            Text(asset.assetFilename ?: asset.assetKey, fontWeight = FontWeight.SemiBold)
                            Text("Asset key: " + asset.assetKey, fontSize = 11.sp)
                            Text(
                                "Loại: " + (asset.assetDimension ?: "chưa phân loại") +
                                    " · " + (asset.extension ?: asset.assetType ?: "—")
                            )
                            Text("ShortID: " + (asset.shortId ?: "—") + " · UUID: " + (asset.uuid ?: "—"), fontSize = 12.sp)
                            Text(
                                when {
                                    asset.storedInRepository -> "Đã lưu tệp thật trong kho"
                                    asset.presentInApk -> "Có trong APK, chưa có tệp trích xuất trong kho"
                                    else -> "Chỉ có metadata hoặc tham chiếu"
                                },
                                fontWeight = FontWeight.Medium,
                                color = MaterialTheme.colorScheme.primary
                            )
                            asset.storagePath?.let {
                                Text("Vị trí: " + it, fontSize = 11.sp)
                            }
                            asset.sha256?.let {
                                Text("SHA-256: " + it, fontSize = 10.sp)
                            }
                        }
                    }
                }
            }
        }
    }
}
