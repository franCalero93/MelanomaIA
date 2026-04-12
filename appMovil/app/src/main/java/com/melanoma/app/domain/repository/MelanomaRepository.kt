package com.melanoma.app.domain.repository

import java.io.File

interface MelanomaRepository {
    suspend fun predictMelanoma(imageFile: File): Result<String>
}
