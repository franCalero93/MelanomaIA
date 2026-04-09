package com.melanoma.app.domain.usecase

import com.melanoma.app.domain.repository.MelanomaRepository
import java.io.File
import javax.inject.Inject

class PredictMelanomaUseCase @Inject constructor(
    private val repository: MelanomaRepository
) {
    suspend operator fun invoke(imageFile: File): Result<String> {
        return repository.predictMelanoma(imageFile)
    }
}
