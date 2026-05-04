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

    @POST("login")
    suspend fun login(
        @retrofit2.http.Body request: LoginRequest
    ): AuthResponse

    @POST("register")
    suspend fun register(
        @retrofit2.http.Body request: RegisterRequest
    ): AuthResponse

    @retrofit2.http.GET("profile")
    suspend fun getProfile(): UserProfileResponse

    @retrofit2.http.POST("profile")
    suspend fun updateProfile(
        @retrofit2.http.Body profile: UserProfileRequest
    ): MessageResponse

    @retrofit2.http.PATCH("profile/weight")
    suspend fun updateWeight(
        @retrofit2.http.Body weightData: UpdateWeightRequest
    ): MessageResponse

    @retrofit2.http.GET("predictions")
    suspend fun getPredictions(
        @retrofit2.http.Query("query") query: String? = null
    ): List<HistoryItem>
}

data class HistoryItem(
    @SerializedName("case_id") val caseId: Int,
    @SerializedName("image_path") val imagePath: String,
    val prediction: String,
    val type: String,
    val probabilities: Map<String, Double>,
    val screening: ScreeningData?,
    @SerializedName("created_at") val createdAt: String,
    @SerializedName("user_name") val userName: String
)

data class ScreeningData(
    val score: Double,
    val flags: List<String>,
    val action: String,
    @SerializedName("is_high_risk") val isHighRisk: Boolean
)

data class PredictionResponse(
    @SerializedName("case_id") val caseId: Int,
    val prediction: String,
    val type: String,
    val probabilities: Map<String, Double>,
    val screening: ScreeningData
)

data class LoginRequest(
    val email: String,
    @SerializedName("password") val password: String
)

data class RegisterRequest(
    val email: String,
    @SerializedName("password") val password: String,
    @SerializedName("full_name") val fullName: String
)

data class AuthResponse(
    @SerializedName("access_token") val accessToken: String,
    @SerializedName("token_type") val tokenType: String,
    @SerializedName("user") val user: UserResponse
)

data class UserResponse(
    val id: String,
    val email: String,
    @SerializedName("full_name") val fullName: String
)

data class UserProfileResponse(
    val edad: Int?,
    val antecedentes: String?,
    val profesion: String?,
    val cp: String?,
    val weight: Double?,
    val name: String?
)

data class UserProfileRequest(
    val edad: Int?,
    val antecedentes: String?,
    val profesion: String?,
    val cp: String?
)

data class UpdateWeightRequest(
    val weight: Double
)

data class MessageResponse(
    val message: String
)
