package com.apodix.scanner.ui.splash

import androidx.compose.animation.core.*
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.blur
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.scale
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.apodix.scanner.R
import com.apodix.scanner.theme.GoldSecondary
import com.apodix.scanner.theme.GoldSecondaryLight
import com.apodix.scanner.ui.components.ApodixIconGradient
import kotlinx.coroutines.delay

@Composable
fun SplashScreen(onNavigateToMain: () -> Unit) {
    var start by remember { mutableStateOf(false) }

    // App-icon tile: bouncy spring reveal
    val tileScale by animateFloatAsState(
        targetValue = if (start) 1f else 0.55f,
        animationSpec = spring(dampingRatio = Spring.DampingRatioMediumBouncy, stiffness = Spring.StiffnessLow),
        label = "tileScale"
    )
    val tileAlpha by animateFloatAsState(
        targetValue = if (start) 1f else 0f,
        animationSpec = tween(500, easing = FastOutSlowInEasing),
        label = "tileAlpha"
    )
    val wordAlpha by animateFloatAsState(
        targetValue = if (start) 1f else 0f,
        animationSpec = tween(600, delayMillis = 450, easing = FastOutSlowInEasing),
        label = "wordAlpha"
    )
    val wordOffset by animateFloatAsState(
        targetValue = if (start) 0f else 24f,
        animationSpec = tween(600, delayMillis = 450, easing = FastOutSlowInEasing),
        label = "wordOffset"
    )
    val accentWidth by animateFloatAsState(
        targetValue = if (start) 1f else 0f,
        animationSpec = tween(700, delayMillis = 750, easing = FastOutSlowInEasing),
        label = "accentWidth"
    )
    val subAlpha by animateFloatAsState(
        targetValue = if (start) 1f else 0f,
        animationSpec = tween(600, delayMillis = 950, easing = FastOutSlowInEasing),
        label = "subAlpha"
    )

    // Continuous: glow pulse + scanner sweep
    val inf = rememberInfiniteTransition(label = "inf")
    val glowPulse by inf.animateFloat(
        0.85f, 1.15f,
        infiniteRepeatable(tween(1800, easing = EaseInOutSine), RepeatMode.Reverse),
        label = "glow"
    )
    val scanY by inf.animateFloat(
        0f, 1f,
        infiniteRepeatable(tween(1500, easing = EaseInOutSine), RepeatMode.Reverse),
        label = "scanY"
    )

    LaunchedEffect(Unit) {
        start = true
        delay(2200)
        onNavigateToMain()
    }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(
                Brush.verticalGradient(
                    listOf(Color(0xFF0A1628), Color(0xFF0D2347), Color(0xFF0A1B38))
                )
            ),
        contentAlignment = Alignment.Center
    ) {
        Column(
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.Center
        ) {
            // ── Hero: glowing app-icon tile with scanner sweep ──
            Box(
                modifier = Modifier
                    .scale(tileScale)
                    .alpha(tileAlpha)
                    .size(160.dp),
                contentAlignment = Alignment.Center
            ) {
                // Soft glow halo
                Box(
                    Modifier
                        .size(160.dp)
                        .scale(glowPulse)
                        .blur(36.dp)
                        .clip(CircleShape)
                        .background(
                            Brush.radialGradient(
                                listOf(Color(0xFF2E97F7).copy(alpha = 0.55f), Color.Transparent)
                            )
                        )
                )

                // The app icon tile (gradient + mark) + scanner sweep
                Box(
                    modifier = Modifier
                        .size(116.dp)
                        .clip(RoundedCornerShape(30.dp))
                        .background(ApodixIconGradient),
                    contentAlignment = Alignment.Center
                ) {
                    Image(
                        painter = painterResource(R.drawable.ic_launcher_foreground),
                        contentDescription = "Apodix",
                        modifier = Modifier.fillMaxSize(),
                        contentScale = ContentScale.Fit
                    )
                    // Gold scanner sweep line
                    Box(
                        modifier = Modifier
                            .fillMaxWidth()
                            .height(2.5.dp)
                            .align(Alignment.TopCenter)
                            .offset(y = (116 * scanY).dp)
                            .background(
                                Brush.horizontalGradient(
                                    listOf(Color.Transparent, GoldSecondaryLight.copy(alpha = 0.95f), Color.Transparent)
                                )
                            )
                    )
                }
            }

            Spacer(Modifier.height(30.dp))

            // ── Wordmark ──
            Text(
                "Apodix",
                fontSize = 42.sp,
                fontWeight = FontWeight.ExtraBold,
                color = Color.White,
                letterSpacing = 2.sp,
                modifier = Modifier
                    .alpha(wordAlpha)
                    .offset(y = wordOffset.dp)
            )

            Spacer(Modifier.height(12.dp))

            // Animated gradient accent line (draws in)
            Box(
                modifier = Modifier
                    .height(4.dp)
                    .width((120 * accentWidth).dp)
                    .clip(RoundedCornerShape(2.dp))
                    .background(
                        Brush.horizontalGradient(listOf(GoldSecondaryLight, GoldSecondary, Color(0xFF2E97F7)))
                    )
            )

            Spacer(Modifier.height(14.dp))

            Text(
                "Οι αποδείξεις σου, οργανωμένες",
                fontSize = 15.sp,
                fontWeight = FontWeight.Medium,
                color = Color.White.copy(alpha = 0.62f),
                letterSpacing = 0.5.sp,
                modifier = Modifier.alpha(subAlpha)
            )
        }

        Text(
            "v1.0",
            fontSize = 12.sp,
            color = Color.White.copy(alpha = 0.25f),
            modifier = Modifier
                .align(Alignment.BottomCenter)
                .padding(bottom = 32.dp)
                .alpha(subAlpha)
        )
    }
}
