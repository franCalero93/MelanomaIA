package com.melanoma.app.data.remote

import com.google.gson.annotations.SerializedName
import retrofit2.http.POST
import retrofit2.http.Multipart
import retrofit2.http.Part
import okhttp3.MultipartBody
import okhttp3.RequestBody

interface ApiService {
    @Multipart
    @POST("predict")
    suspend fun uploadImage(
        @Part file: MultipartBody.Part,
        @Part("age") age: RequestBody? = null,
        @Part("history_melanoma") historyMelanoma: RequestBody? = null,
        @Part("recent_changes") recentChanges: RequestBody? = null
    ): PredictionResponse
}

data class ScreeningData(
    val score: Double,
    val flags: List<String>,
    val action: String,
    @SerializedName("is_high_risk") val isHighRisk: Boolean
)

data class PredictionResponse(
    val prediction: String,
    val type: String,
    val probabilities: Map<String, Double>,
    val screening: ScreeningData
)
