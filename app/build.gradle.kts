import org.jetbrains.kotlin.gradle.dsl.JvmTarget
import java.io.ByteArrayOutputStream
import java.net.HttpURLConnection
import java.net.URI
import java.net.URL

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.plugin.compose")
}

android {
    namespace = "com.coc.lio"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.coc.lio"
        minSdk = 24
        targetSdk = 35
        versionCode = System.getenv("VERSION_CODE")?.toIntOrNull() ?: 1
        versionName = System.getenv("VERSION_NAME") ?: "1.0.0"
        val cocApiBaseUrl = System.getenv("COC_API_BASE_URL")
            ?: "https://coc-lio-auth-api.coc-lio-huyhoahaikba.workers.dev"
        buildConfigField("String", "COC_API_BASE_URL", "\"" + cocApiBaseUrl.replace("\"", "") + "\"")
    }

    signingConfigs {
        create("release") {
            val keystorePath = System.getenv("ANDROID_KEYSTORE_FILE")
            if (!keystorePath.isNullOrBlank()) {
                storeFile = file(keystorePath)
            }
            storePassword = System.getenv("ANDROID_KEYSTORE_PASSWORD")
            keyAlias = System.getenv("ANDROID_KEY_ALIAS")
            keyPassword = System.getenv("ANDROID_KEY_PASSWORD")
        }
    }

    buildTypes {
        getByName("release") {
            signingConfig = signingConfigs.getByName("release")
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }
    }

    buildFeatures {
        compose = true
        buildConfig = true
    }

    compileOptions {
        isCoreLibraryDesugaringEnabled = true
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    packaging {
        resources {
            excludes += "/META-INF/{AL2.0,LGPL2.1}"
        }
    }
}

// Individually verified official Supercell Support artwork is fetched into generated
// Android resources at build time. Catalogue FanKit images are bundled in source resources.
// Failed Support downloads simply leave that individual item without artwork; no vector
// or generated game-art substitute is displayed.
val officialCocArtworkFiles = linkedMapOf(
    "1000064" to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530518696731",
    "1000071" to "https://support.supercell.com/images/CC_HeroHallLevel1.png?v=1780928813",
    "1000105" to "https://sc-clashofclans.zendesk.com/hc/article_attachments/58611139518491",
    "1000106" to "https://sc-clashofclans.zendesk.com/hc/article_attachments/58611596200603",
    "1000107" to "https://sc-clashofclans.zendesk.com/hc/article_attachments/58611094815131",
    "1000108" to "https://sc-clashofclans.zendesk.com/hc/article_attachments/58611094818459",
    "26000153" to "https://sc-clashofclans.zendesk.com/hc/article_attachments/58611139520539",
    "28000003" to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530536905371",
    "28000005" to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530548869659",
    "4000033" to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530570759451",
    "4000034" to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530499033243",
    "4000035" to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530482532635",
    "4000037" to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530499728411",
    "4000038" to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530544660763",
    "4000041" to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530533191835",
    "4000042" to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530541956635",
    "4000070" to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530554601883",
    "4000106" to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530570946587",
    "resource_capital_gold" to "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530526075675"
)
val officialCocGeneratedResRoot = layout.buildDirectory.dir("generated/officialCoc/res")
val downloadOfficialCocArtwork by tasks.registering {
    outputs.dir(officialCocGeneratedResRoot)
    outputs.upToDateWhen {
        val drawableDir = officialCocGeneratedResRoot.get().asFile.resolve("drawable-nodpi")
        officialCocArtworkFiles.keys.all { dataId ->
            drawableDir.listFiles()?.any {
                it.nameWithoutExtension == "coc_official_$dataId" && it.length() > 0L
            } == true
        }
    }
    doLast {
        val drawableDir = officialCocGeneratedResRoot.get().asFile.resolve("drawable-nodpi")
        drawableDir.mkdirs()
        officialCocArtworkFiles.forEach { (assetKey, sourceUrl) ->
            val resourceName = "coc_official_$assetKey"
            val alreadyDownloaded = drawableDir.listFiles()?.any {
                it.nameWithoutExtension == resourceName && it.length() > 0L
            } == true
            if (alreadyDownloaded) return@forEach

            runCatching {
                val sourceUri = URI(sourceUrl)
                require(sourceUri.scheme.equals("https", ignoreCase = true))
                require(
                    sourceUri.host.equals("sc-clashofclans.zendesk.com", ignoreCase = true) ||
                        sourceUri.host.equals("support.supercell.com", ignoreCase = true)
                ) { "Unapproved Supercell artwork host." }

                val connection = URL(sourceUrl).openConnection() as HttpURLConnection
                connection.connectTimeout = 15_000
                connection.readTimeout = 25_000
                connection.instanceFollowRedirects = true
                connection.setRequestProperty("User-Agent", "COC-LIO-Official-Asset-Sync")
                try {
                    val status = connection.responseCode
                    require(status in 200..299) { "HTTP $status" }
                    val contentType = connection.contentType?.substringBefore(';')?.trim()?.lowercase()
                    require(
                        contentType == null ||
                            contentType.startsWith("image/") ||
                            contentType == "application/octet-stream"
                    ) { "Unexpected content type: $contentType" }

                    val bytes = connection.inputStream.use { input ->
                        val output = ByteArrayOutputStream()
                        val buffer = ByteArray(8 * 1024)
                        var total = 0
                        while (true) {
                            val count = input.read(buffer)
                            if (count < 0) break
                            total += count
                            require(total <= 10 * 1024 * 1024) { "Image exceeds 10 MB limit." }
                            output.write(buffer, 0, count)
                        }
                        output.toByteArray()
                    }
                    require(bytes.size >= 12) { "Image response is empty or truncated." }

                    val extension = when {
                        bytes.size >= 8 &&
                            bytes[0] == 0x89.toByte() &&
                            bytes[1] == 0x50.toByte() &&
                            bytes[2] == 0x4E.toByte() &&
                            bytes[3] == 0x47.toByte() -> "png"
                        bytes.size >= 12 &&
                            String(bytes, 0, 4, Charsets.US_ASCII) == "RIFF" &&
                            String(bytes, 8, 4, Charsets.US_ASCII) == "WEBP" -> "webp"
                        bytes[0] == 0xFF.toByte() && bytes[1] == 0xD8.toByte() -> "jpg"
                        else -> error("Downloaded file is not a supported PNG, WebP or JPEG image.")
                    }

                    drawableDir.resolve("$resourceName.$extension").writeBytes(bytes)
                    logger.lifecycle("COC-LIO: bundled official artwork for asset $assetKey")
                } finally {
                    connection.disconnect()
                }
            }.onFailure { failure ->
                logger.warn("COC-LIO: official artwork $assetKey unavailable; no unverified replacement will be shown (${failure.message}).")
            }
        }
    }
}
android.sourceSets.getByName("main").res.srcDir(officialCocGeneratedResRoot)
tasks.configureEach {
    val needsGeneratedCocRes =
        name.contains("Resources", ignoreCase = true) ||
            (name.startsWith("map") && name.endsWith("SourceSetPaths")) ||
            name.startsWith("extractDeepLinks")
    if (needsGeneratedCocRes) {
        dependsOn(downloadOfficialCocArtwork)
    }
}

kotlin {
    compilerOptions {
        jvmTarget = JvmTarget.fromTarget("17")
    }
}

dependencies {
    coreLibraryDesugaring("com.android.tools:desugar_jdk_libs:2.1.5")
    implementation("androidx.core:core-ktx:1.15.0")
    implementation("androidx.work:work-runtime-ktx:2.10.0")
    implementation("androidx.credentials:credentials:1.6.0")
    implementation("androidx.credentials:credentials-play-services-auth:1.6.0")
    implementation("com.google.android.libraries.identity.googleid:googleid:1.2.1")
    implementation("androidx.activity:activity-compose:1.10.1")
    implementation("androidx.lifecycle:lifecycle-runtime-ktx:2.8.7")
    implementation(platform("androidx.compose:compose-bom:2025.03.01"))
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.ui:ui-tooling-preview")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.compose.material:material-icons-extended")
    implementation("io.coil-kt:coil-compose:2.7.0")
    debugImplementation("androidx.compose.ui:ui-tooling")
    testImplementation("junit:junit:4.13.2")
    testImplementation("org.json:json:20240303")
}
