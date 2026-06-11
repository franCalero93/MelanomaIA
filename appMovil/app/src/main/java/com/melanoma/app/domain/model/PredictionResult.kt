package com.melanoma.app.domain.model

data class ClinicalScreening(
    val score: Double,
    val flags: List<String>,
    val action: String,
    val isHighRisk: Boolean
)

data class PredictionResult(
    val id: Int? = null,
    val prediction: String,
    val type: String,
    val probabilities: Map<String, Double>,
    val screening: ClinicalScreening
)
