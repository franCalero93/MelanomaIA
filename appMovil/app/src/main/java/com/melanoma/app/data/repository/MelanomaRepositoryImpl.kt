package com.melanoma.app.data.repository

import com.melanoma.app.data.remote.ApiService
import com.melanoma.app.data.remote.UpdateWeightRequest
import com.melanoma.app.data.remote.UserProfileRequest
import com.melanoma.app.domain.model.DiagnosisHistory
import com.melanoma.app.domain.model.UserProfile
import com.melanoma.app.domain.model.User
import com.melanoma.app.domain.repository.MelanomaRepository
import okhttp3.MediaType.Companion.toMediaTypeOrNull
import okhttp3.MultipartBody
import okhttp3.RequestBody.Companion.asRequestBody
import java.io.File
import javax.inject.Inject
import com.melanoma.app.core.utils.TokenManager
import com.melanoma.app.data.remote.LoginRequest
import com.melanoma.app.data.remote.RegisterRequest

import com.melanoma.app.domain.model.ClinicalScreening
import com.melanoma.app.domain.model.PredictionResult

class MelanomaRepositoryImpl @Inject constructor(
    private val apiService: ApiService,
    private val tokenManager: TokenManager
) : MelanomaRepository {
    
    override suspend fun predictMelanoma(imageFile: File): Result<PredictionResult> {
        return try {
            val requestFile = imageFile.asRequestBody("image/jpeg".toMediaTypeOrNull())
            val body = MultipartBody.Part.createFormData("file", imageFile.name, requestFile)
            
            val response = apiService.uploadImage(body)
            
            val domainResult = PredictionResult(
                id = response.caseId,
                prediction = response.prediction,
                type = response.type,
                probabilities = response.probabilities,
                screening = ClinicalScreening(
                    score = response.screening.score,
                    flags = response.screening.flags,
                    action = response.screening.action,
                    isHighRisk = response.screening.isHighRisk
                )
            )
            
            Result.success(domainResult)
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    override suspend fun login(email: String, password: String): Result<User> {
        return try {
            val response = apiService.login(LoginRequest(email, password))
            
            // Persist session
            tokenManager.saveToken(response.accessToken)
            tokenManager.saveUserId(response.user.id)
            
            Result.success(User(
                id = response.user.id,
                email = response.user.email,
                fullName = response.user.fullName,
                token = response.accessToken
            ))
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    override suspend fun register(email: String, password: String, fullName: String): Result<User> {
        return try {
            val response = apiService.register(RegisterRequest(email, password, fullName))
            
            // Persist session
            tokenManager.saveToken(response.accessToken)
            tokenManager.saveUserId(response.user.id)
            
            Result.success(User(
                id = response.user.id,
                email = response.user.email,
                fullName = response.user.fullName,
                token = response.accessToken
            ))
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    override suspend fun getProfile(): Result<UserProfile> {
        return try {
            val response = apiService.getProfile()
            Result.success(UserProfile(
                age = response.edad,
                historyMelanoma = response.antecedentes,
                profession = response.profesion,
                zipCode = response.cp,
                weight = response.weight,
                name = response.name
            ))
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    override suspend fun updateProfile(profile: UserProfile): Result<String> {
        return try {
            val response = apiService.updateProfile(UserProfileRequest(
                edad = profile.age,
                antecedentes = profile.historyMelanoma,
                profesion = profile.profession,
                cp = profile.zipCode
            ))
            Result.success(response.message)
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    override suspend fun updateWeight(weight: Double): Result<String> {
        return try {
            val response = apiService.updateWeight(UpdateWeightRequest(weight))
            Result.success(response.message)
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    override suspend fun getHistory(query: String?): Result<List<DiagnosisHistory>> {
        return try {
            val response = apiService.getPredictions(query)
            Result.success(response.map { item ->
                val bestClass = item.probabilities.maxByOrNull { it.value }
                val diagnosisName = bestClass?.key ?: item.prediction
                val confidence = bestClass?.value ?: 0.0

                DiagnosisHistory(
                    id = item.caseId,
                    imagePath = item.imagePath,
                    result = diagnosisName,
                    type = item.type,
                    date = item.createdAt,
                    confidence = confidence,
                    probabilities = item.probabilities,
                    screening = item.screening?.let {
                        ClinicalScreening(
                            score = it.score,
                            flags = it.flags,
                            action = it.action,
                            isHighRisk = it.isHighRisk
                        )
                    }
                )
            })
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
}
