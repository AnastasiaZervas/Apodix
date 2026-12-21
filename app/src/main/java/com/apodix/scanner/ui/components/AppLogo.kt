package com.apodix.scanner.ui.components

import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import com.apodix.scanner.R

/** The Apodix launcher-icon gradient (matches res/drawable/ic_launcher_background.xml). */
val ApodixIconGradient = Brush.linearGradient(
    0.0f to Color(0xFF2E97F7),
    0.45f to Color(0xFF1565C0),
    1.0f to Color(0xFF0A357E)
)

/**
 * The Apodix app-icon as a reusable tile (gradient squircle + receipt/check mark). Works on
 * any background, so it can brand the splash, app bars and empty states consistently.
 */
@Composable
fun AppLogoTile(
    modifier: Modifier = Modifier,
    size: Dp = 56.dp,
    cornerPercent: Float = 0.28f
) {
    Box(
        modifier = modifier
            .size(size)
            .clip(RoundedCornerShape(size * cornerPercent))
            .background(ApodixIconGradient)
    ) {
        Image(
            painter = painterResource(R.drawable.ic_launcher_foreground),
            contentDescription = "Apodix",
            modifier = Modifier.fillMaxSize().padding(size * 0.02f),
            contentScale = ContentScale.Fit
        )
    }
}
