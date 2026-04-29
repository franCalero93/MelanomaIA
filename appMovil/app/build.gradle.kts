import java.net.NetworkInterface
import java.net.DatagramSocket
import java.net.InetAddress
import java.util.Properties
import java.io.FileInputStream

plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.android)
    alias(libs.plugins.kotlin.compose)
    alias(libs.plugins.hilt.android)
    alias(libs.plugins.ksp)
}

fun getLocalIpAddress(): String {
    try {
        val propsFile = rootProject.file("local.properties")
        if (propsFile.exists()) {
            val props = Properties()
            val stream = FileInputStream(propsFile)
            props.load(stream)
            stream.close()
            val manualIp = props.getProperty("server.ip")
            if (manualIp != null && manualIp.isNotEmpty()) return manualIp
        }
    } catch (e: Exception) {}

    try {
        val s = DatagramSocket()
        s.connect(InetAddress.getByName("8.8.8.8"), 80)
        val ip = s.localAddress.hostAddress
        s.close()
        if (ip != null && ip.isNotEmpty() && ip != "0.0.0.0") return ip
    } catch (e: Exception) {}

    try {
        val en = NetworkInterface.getNetworkInterfaces()
        while (en.hasMoreElements()) {
            val ni = en.nextElement()
            if (ni.isLoopback || !ni.isUp) continue
            val addrs = ni.inetAddresses
            while (addrs.hasMoreElements()) {
                val addr = addrs.nextElement()
                if (!addr.isLoopbackAddress && !addr.hostAddress.contains(":")) {
                    return addr.hostAddress
                }
            }
        }
    } catch (e: Exception) {}
    
    return "10.0.2.2"
}

android {
    namespace = "com.melanoma.app"
    compileSdk = 36

    defaultConfig {
        applicationId = "com.melanoma.app"
        minSdk = 24
        targetSdk = 36
        versionCode = 1
        versionName = "1.0"

        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
        
        val ip = getLocalIpAddress()
        buildConfigField("String", "BASE_URL", "\"http://${ip}:8000/\"")
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_11
        targetCompatibility = JavaVersion.VERSION_11
    }
    kotlinOptions {
        jvmTarget = "11"
    }
    buildFeatures {
        compose = true
        buildConfig = true
    }
}

dependencies {

    implementation(libs.androidx.core.ktx)
    implementation(libs.androidx.lifecycle.runtime.ktx)
    implementation(libs.androidx.activity.compose)
    implementation(platform(libs.androidx.compose.bom))
    implementation(libs.androidx.compose.ui)
    implementation(libs.androidx.compose.ui.graphics)
    implementation(libs.androidx.compose.ui.tooling.preview)
    implementation(libs.androidx.compose.material3)
    implementation(libs.androidx.compose.material.icons.extended)
    testImplementation(libs.junit)
    androidTestImplementation(libs.androidx.junit)
    androidTestImplementation(libs.androidx.espresso.core)
    androidTestImplementation(platform(libs.androidx.compose.bom))
    androidTestImplementation(libs.androidx.compose.ui.test.junit4)
    debugImplementation(libs.androidx.compose.ui.tooling)
    debugImplementation(libs.androidx.compose.ui.test.manifest)
    
    // Clean Architecture & MVVM core libraries
    implementation(libs.hilt.android)
    ksp(libs.hilt.compiler)
    implementation(libs.androidx.hilt.navigation.compose)
    
    implementation(libs.retrofit)
    implementation(libs.retrofit.converter.gson)
    implementation(libs.okhttp.logging)
    
    implementation(libs.androidx.navigation.compose)
    implementation(libs.androidx.lifecycle.viewmodel.compose)
    implementation(libs.coil.compose)
}