package com.apodix.scanner.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

private val DarkColorScheme = darkColorScheme(
    primary              = Color(0xFF90CAF9),  // Light Blue for dark surfaces
    onPrimary            = Color(0xFF003C8F),
    primaryContainer     = NavyDark,
    onPrimaryContainer   = Color(0xFFD6E4FF),
    secondary            = GoldSecondaryLight,
    onSecondary          = Color(0xFF00251A),
    secondaryContainer   = Color(0xFF005048),
    onSecondaryContainer = Color(0xFFB2DFDB),
    background           = Color(0xFF101820),
    surface              = Color(0xFF1A2332),
    onBackground         = Color(0xFFE8F0FE),
    onSurface            = Color(0xFFE8F0FE),
    surfaceVariant       = Color(0xFF1E2D40),
    onSurfaceVariant     = Color(0xFFB0C4DE),
    error                = Color(0xFFEF9A9A),
    outline              = Color(0xFF37516A)
)

private val LightColorScheme = lightColorScheme(
    primary              = NavyPrimary,
    onPrimary            = WhiteSurface,
    primaryContainer     = Color(0xFFD6E4FF),
    onPrimaryContainer   = NavyDark,
    secondary            = GoldSecondary,
    onSecondary          = WhiteSurface,
    secondaryContainer   = Color(0xFFB2DFDB),
    onSecondaryContainer = Color(0xFF004D40),
    background           = GrayBackground,
    surface              = WhiteSurface,
    onBackground         = Color(0xFF0D1B2E),
    onSurface            = Color(0xFF0D1B2E),
    surfaceVariant       = Color(0xFFECF1FB),
    onSurfaceVariant     = Color(0xFF3A4F6A),
    error                = ErrorRed,
    outline              = Color(0xFFB0C4D8)
)

@Composable
fun ApodixTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    content: @Composable () -> Unit
) {
    val colorScheme = if (darkTheme) DarkColorScheme else LightColorScheme

    MaterialTheme(
        colorScheme = colorScheme,
        typography = Typography,
        content = content
    )
}
