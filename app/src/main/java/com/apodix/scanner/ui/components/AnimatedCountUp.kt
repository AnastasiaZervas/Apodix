package com.apodix.scanner.ui.components

import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.tween
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.TextStyle
import java.util.Locale

@Composable
fun AnimatedCountUp(
    targetValue: Double,
    modifier: Modifier = Modifier,
    style: TextStyle = TextStyle.Default,
    durationMillis: Int = 1000
) {
    var trigger by remember { mutableStateOf(false) }
    
    // Trigger the animation when recomposed or mounted
    LaunchedEffect(targetValue) {
        trigger = true
    }

    val animatedValue by animateFloatAsState(
        targetValue = if (trigger) targetValue.toFloat() else 0f,
        animationSpec = tween(durationMillis = durationMillis),
        label = "countUp"
    )

    val formattedText = remember(animatedValue) {
        // Format with comma decimal separator for Greek locale
        String.format(Locale("el", "GR"), "€%,.2f", animatedValue)
    }

    Text(
        text = formattedText,
        style = style,
        modifier = modifier
    )
}
