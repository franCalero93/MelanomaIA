package com.melanoma.app.presentation.viewmodel

import androidx.compose.runtime.State
import androidx.compose.runtime.mutableStateOf
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.melanoma.app.domain.model.DiagnosisHistory
import com.melanoma.app.domain.usecase.GetHistoryUseCase
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class HistoryViewModel @Inject constructor(
    private val getHistoryUseCase: GetHistoryUseCase
) : ViewModel() {

    private val _historyState = mutableStateOf<HistoryState>(HistoryState.Idle)
    val historyState: State<HistoryState> = _historyState

    fun fetchHistory(query: String? = null) {
        viewModelScope.launch {
            _historyState.value = HistoryState.Loading
            val result = getHistoryUseCase(query)
            result.onSuccess {
                _historyState.value = HistoryState.Success(it)
            }.onFailure {
                _historyState.value = HistoryState.Error(it.message ?: "Error al cargar historial")
            }
        }
    }
}

sealed class HistoryState {
    object Idle : HistoryState()
    object Loading : HistoryState()
    data class Success(val items: List<DiagnosisHistory>) : HistoryState()
    data class Error(val message: String) : HistoryState()
}
