package com.melanoma.app.domain.model

data class User(
    val id: String,
    val email: String,
    val fullName: String,
    val token: String? = null
)
