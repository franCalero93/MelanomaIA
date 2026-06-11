package com.melanoma.app.domain.model

data class DiagnosisHistory(
    val id: Int? = null,
    val imagePath: String,
    val result: String,
    val type: String,
    val date: String,
    val confidence: Double,
    val probabilities: Map<String, Double> = emptyMap(),
    val screening: ClinicalScreening? = null
)
