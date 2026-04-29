package com.melanoma.app.presentation.viewmodel

import com.melanoma.app.domain.model.PredictionResult
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.melanoma.app.domain.usecase.PredictMelanomaUseCase
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import java.io.File
import javax.inject.Inject

@HiltViewModel
class DiagnosticViewModel @Inject constructor(
    private val predictMelanomaUseCase: PredictMelanomaUseCase
) : ViewModel() {

    private val _predictionState = MutableStateFlow<PredictionState>(PredictionState.Idle)
    val predictionState: StateFlow<PredictionState> = _predictionState

    fun predict(imageFile: File) {
        viewModelScope.launch {
            _predictionState.value = PredictionState.Loading
            val result = predictMelanomaUseCase(imageFile)
            result.onSuccess {
                _predictionState.value = PredictionState.Success(it)
            }.onFailure {
                _predictionState.value = PredictionState.Error(it.message ?: "Ocurrió un error")
            }
        }
    }

    fun showResult(result: PredictionResult) {
        _predictionState.value = PredictionState.Success(result)
    }

    fun clearState() {
        _predictionState.value = PredictionState.Idle
    }
}

sealed class PredictionState {
    object Idle : PredictionState()
    object Loading : PredictionState()
    data class Success(val result: PredictionResult) : PredictionState()
    data class Error(val message: String) : PredictionState()
}
