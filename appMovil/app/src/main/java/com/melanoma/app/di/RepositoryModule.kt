package com.melanoma.app.di

import com.melanoma.app.data.remote.ApiService
import com.melanoma.app.data.repository.MelanomaRepositoryImpl
import com.melanoma.app.domain.repository.MelanomaRepository
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.components.SingletonComponent
import retrofit2.Retrofit
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
object RepositoryModule {

    @Provides
    @Singleton
    fun provideApiService(retrofit: Retrofit): ApiService {
        return retrofit.create(ApiService::class.java)
    }

    @Provides
    @Singleton
    fun provideMelanomaRepository(apiService: ApiService): MelanomaRepository {
        return MelanomaRepositoryImpl(apiService)
    }
}
