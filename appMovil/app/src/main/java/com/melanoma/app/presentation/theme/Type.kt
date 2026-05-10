package com.melanoma.app.presentation.theme

import androidx.compose.material3.Typography
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.*
import androidx.compose.ui.unit.sp
import com.melanoma.app.R

val AppTypography = Typography(
    titleLarge = TextStyle(
        fontFamily = FontFamily(Font(R.font.manrope_bold)),
        fontSize = 22.sp
    ),
    bodyLarge = TextStyle(
        fontFamily = FontFamily(Font(R.font.manrope_regular)),
        fontSize = 16.sp
    ),
    labelLarge = TextStyle(
        fontFamily = FontFamily(Font(R.font.manrope_bold)),
        fontSize = 14.sp
    )
)

// Legacy name for compatibility with default components
val Typography = AppTypography