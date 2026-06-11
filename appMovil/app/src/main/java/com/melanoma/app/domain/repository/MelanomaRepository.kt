package com.melanoma.app.domain.repository

import com.melanoma.app.domain.model.PredictionResult
import com.melanoma.app.domain.model.User
import com.melanoma.app.domain.model.UserProfile
import java.io.File

interface MelanomaRepository {
    suspend fun predictMelanoma(imageFile: File): Result<PredictionResult>
    suspend fun login(email: String, password: String): Result<User>
    suspend fun register(email: String, password: String, fullName: String): Result<User>
    suspend fun getProfile(): Result<UserProfile>
    suspend fun updateProfile(profile: UserProfile): Result<String>
    suspend fun updateWeight(weight: Double): Result<String>
    suspend fun getHistory(query: String? = null): Result<List<com.melanoma.app.domain.model.DiagnosisHistory>>
}
