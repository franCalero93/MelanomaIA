package com.melanoma.app.presentation.viewmodel

import androidx.compose.runtime.State
import androidx.compose.runtime.mutableStateOf
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.melanoma.app.domain.model.UserProfile
import com.melanoma.app.domain.repository.MelanomaRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.launch
import javax.inject.Inject

sealed class ProfileState {
    object Idle : ProfileState()
    object Loading : ProfileState()
    data class Success(val profile: UserProfile) : ProfileState()
    data class Error(val message: String) : ProfileState()
}

@HiltViewModel
class ProfileViewModel @Inject constructor(
    private val repository: MelanomaRepository
) : ViewModel() {

    private val _profileState = mutableStateOf<ProfileState>(ProfileState.Idle)
    val profileState: State<ProfileState> = _profileState

    private val _updateState = mutableStateOf<ResultState>(ResultState.Idle)
    val updateState: State<ResultState> = _updateState

    fun getProfile() {
        _profileState.value = ProfileState.Loading
        viewModelScope.launch {
            repository.getProfile()
                .onSuccess { _profileState.value = ProfileState.Success(it) }
                .onFailure { _profileState.value = ProfileState.Error(it.message ?: "Error al cargar perfil") }
        }
    }

    fun updateProfile(profile: UserProfile) {
        _updateState.value = ResultState.Loading
        viewModelScope.launch {
            repository.updateProfile(profile)
                .onSuccess { _updateState.value = ResultState.Success(it) }
                .onFailure { _updateState.value = ResultState.Error(it.message ?: "Error al actualizar perfil") }
        }
    }

    fun updateWeight(weight: Double) {
        _updateState.value = ResultState.Loading
        viewModelScope.launch {
            repository.updateWeight(weight)
                .onSuccess { _updateState.value = ResultState.Success(it) }
                .onFailure { _updateState.value = ResultState.Error(it.message ?: "Error al actualizar peso") }
        }
    }
    
    fun resetUpdateState() {
        _updateState.value = ResultState.Idle
    }
}

sealed class ResultState {
    object Idle : ResultState()
    object Loading : ResultState()
    data class Success(val message: String) : ResultState()
    data class Error(val message: String) : ResultState()
}
