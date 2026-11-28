import org.jetbrains.kotlin.gradle.dsl.JvmTarget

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
        val firebaseApiKey = System.getenv("COC_LIO_FIREBASE_API_KEY").orEmpty()
        val firebaseAppId = System.getenv("COC_LIO_FIREBASE_APP_ID").orEmpty()
        val firebaseProjectId = System.getenv("COC_LIO_FIREBASE_PROJECT_ID").orEmpty()
        val firebaseSenderId = System.getenv("COC_LIO_FIREBASE_SENDER_ID").orEmpty()
        buildConfigField("String", "FIREBASE_API_KEY", "\"" + firebaseApiKey.replace("\\", "").replace("\"", "") + "\"")
        buildConfigField("String", "FIREBASE_APP_ID", "\"" + firebaseAppId.replace("\\", "").replace("\"", "") + "\"")
        buildConfigField("String", "FIREBASE_PROJECT_ID", "\"" + firebaseProjectId.replace("\\", "").replace("\"", "") + "\"")
        buildConfigField("String", "FIREBASE_SENDER_ID", "\"" + firebaseSenderId.replace("\\", "").replace("\"", "") + "\"")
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

kotlin {
    compilerOptions {
        jvmTarget = JvmTarget.fromTarget("17")
    }
}

dependencies {
    coreLibraryDesugaring("com.android.tools:desugar_jdk_libs:2.1.5")
    implementation("androidx.core:core-ktx:1.15.0")
    implementation("androidx.work:work-runtime-ktx:2.10.0")
    implementation(platform("com.google.firebase:firebase-bom:35.2.0"))
    implementation("com.google.firebase:firebase-messaging")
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
