package com.coc.lio

/**
 * Removes internal numeric data IDs from user-facing upgrade notification names.
 * Unknown generic entries are shown with a neutral label instead of an ID.
 */
internal fun notificationDisplayItemName(raw: String): String {
    val cleaned = raw.trim()
        .replace(Regex("\\s*#\\d+\\s*$"), "")
        .trim()

    return when {
        cleaned.isBlank() -> "Mục chưa được nhận diện"
        cleaned.equals("Mục", ignoreCase = true) -> "Mục chưa được nhận diện"
        else -> cleaned
    }
}
