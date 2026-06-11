package com.melanoma.app.domain.usecase

import com.melanoma.app.domain.model.DiagnosisHistory
import com.melanoma.app.domain.repository.MelanomaRepository
import javax.inject.Inject

class GetHistoryUseCase @Inject constructor(
    private val repository: MelanomaRepository
) {
    suspend operator fun invoke(query: String? = null): Result<List<DiagnosisHistory>> {
        return repository.getHistory(query)
    }
}
