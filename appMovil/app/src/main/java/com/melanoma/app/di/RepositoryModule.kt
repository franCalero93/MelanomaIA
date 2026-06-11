package com.melanoma.app.di

import com.melanoma.app.data.remote.ApiService
import com.melanoma.app.data.repository.MelanomaRepositoryImpl
import com.melanoma.app.domain.repository.MelanomaRepository
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.components.SingletonComponent
import javax.inject.Singleton

import com.melanoma.app.core.utils.TokenManager

@Module
@InstallIn(SingletonComponent::class)
object RepositoryModule {

    @Provides
    @Singleton
    fun provideMelanomaRepository(
        apiService: ApiService,
        tokenManager: TokenManager
    ): MelanomaRepository {
        return MelanomaRepositoryImpl(apiService, tokenManager)
    }
}
