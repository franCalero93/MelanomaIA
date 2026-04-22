package com.melanoma.app.di

import com.melanoma.app.data.remote.ApiService
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.components.SingletonComponent
import okhttp3.OkHttpClient
import okhttp3.logging.HttpLoggingInterceptor
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import java.util.concurrent.TimeUnit
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
object NetworkModule {

    @Provides
    @Singleton
    fun provideOkHttpClient(): OkHttpClient {
        val loggingInterceptor = HttpLoggingInterceptor().apply {
            level = HttpLoggingInterceptor.Level.BODY
        }
        return OkHttpClient.Builder()
            .addInterceptor(loggingInterceptor)
            .connectTimeout(60, TimeUnit.SECONDS)
            .readTimeout(60, TimeUnit.SECONDS)
            .writeTimeout(60, TimeUnit.SECONDS)
            .build()
    }

    @Provides
    @Singleton
    fun provideRetrofit(okHttpClient: OkHttpClient): Retrofit {
        // Lógica de detección automática: 
        // 10.0.2.2 para el emulador, IP LAN para dispositivo físico
        val isEmulator = android.os.Build.FINGERPRINT.contains("generic") || 
                        android.os.Build.MODEL.contains("google_sdk") || 
                        android.os.Build.MODEL.contains("Emulator") || 
                        android.os.Build.MODEL.contains("Android SDK built for x86")
        
        val baseUrl = if (isEmulator) "http://10.0.2.2:8000/" else "http://192.168.1.133:8000/"
        
        println("MelanomaApp: Usando BaseUrl = $baseUrl (Emulator: $isEmulator)")

        return Retrofit.Builder()
            .baseUrl(baseUrl) 
            .client(okHttpClient)
            .addConverterFactory(GsonConverterFactory.create())
            .build()
    }

    @Provides
    @Singleton
    fun provideApiService(retrofit: Retrofit): ApiService {
        return retrofit.create(ApiService::class.java)
    }
}
