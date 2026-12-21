package com.apodix.scanner.ui.components

import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import com.apodix.scanner.domain.model.ReceiptCategory

data class PieChartSlice(
    val category: ReceiptCategory,
    val amount: Double,
    val color: Color
)

/**
 * Premium animated donut chart: rounded segment caps, subtle gaps between slices, a faint
 * track ring for depth, and an eased sweep-in reveal. Optional [centerContent] is overlaid in
 * the hole (e.g. the total amount).
 */
@Composable
fun PieChart(
    slices: List<PieChartSlice>,
    modifier: Modifier = Modifier,
    isDonut: Boolean = true,
    centerContent: (@Composable BoxScope.() -> Unit)? = null
) {
    val total = remember(slices) { slices.sumOf { it.amount } }

    val progress = remember { Animatable(0f) }
    LaunchedEffect(slices) {
        progress.snapTo(0f)
        progress.animateTo(1f, animationSpec = tween(durationMillis = 1100, easing = FastOutSlowInEasing))
    }

    Box(modifier, contentAlignment = Alignment.Center) {
        Canvas(Modifier.fillMaxSize()) {
            val minSize = minOf(size.width, size.height)
            val thickness = minSize * 0.22f
            val inset = thickness / 2f
            val rectSize = Size(minSize - thickness, minSize - thickness)
            val rectOffset = Offset(
                (size.width - minSize) / 2 + inset,
                (size.height - minSize) / 2 + inset
            )

            // Faint background track ring (depth)
            if (isDonut) {
                drawArc(
                    color = Color(0x11000000),
                    startAngle = 0f, sweepAngle = 360f, useCenter = false,
                    topLeft = rectOffset, size = rectSize,
                    style = Stroke(width = thickness)
                )
            }

            if (total <= 0.0) {
                drawArc(
                    color = Color(0x22000000),
                    startAngle = 0f, sweepAngle = 360f, useCenter = false,
                    topLeft = rectOffset, size = rectSize,
                    style = Stroke(width = thickness, cap = StrokeCap.Round)
                )
                return@Canvas
            }

            // Gap between slices (only when there is more than one)
            val gap = if (slices.size > 1) 4f else 0f
            var startAngle = -90f
            for (slice in slices) {
                val full = (slice.amount / total * 360.0).toFloat()
                val sweep = (full - gap).coerceAtLeast(1f) * progress.value
                if (isDonut) {
                    drawArc(
                        color = slice.color,
                        startAngle = startAngle + gap / 2f,
                        sweepAngle = sweep,
                        useCenter = false,
                        topLeft = rectOffset,
                        size = rectSize,
                        style = Stroke(width = thickness, cap = StrokeCap.Round)
                    )
                } else {
                    drawArc(
                        color = slice.color,
                        startAngle = startAngle,
                        sweepAngle = full * progress.value,
                        useCenter = true,
                        topLeft = rectOffset,
                        size = rectSize
                    )
                }
                startAngle += full
            }
        }
        centerContent?.invoke(this)
    }
}
