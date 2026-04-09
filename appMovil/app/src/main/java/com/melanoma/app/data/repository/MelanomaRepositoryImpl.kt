package com.melanoma.app.data.repository

import com.melanoma.app.data.remote.ApiService
import com.melanoma.app.domain.repository.MelanomaRepository
import okhttp3.MediaType.Companion.toMediaTypeOrNull
import okhttp3.MultipartBody
import okhttp3.RequestBody.Companion.asRequestBody
import java.io.File
import javax.inject.Inject

class MelanomaRepositoryImpl @Inject constructor(
    private val apiService: ApiService
) : MelanomaRepository {
    
    override suspend fun predictMelanoma(imageFile: File): Result<String> {
        return try {
            val requestFile = imageFile.asRequestBody("image/jpeg".toMediaTypeOrNull())
            val body = MultipartBody.Part.createFormData("image", imageFile.name, requestFile)
            
            val response = apiService.uploadImage(body)
            Result.success("Predicción: ${response.result} (${response.confidence * 100}%)")
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
}
