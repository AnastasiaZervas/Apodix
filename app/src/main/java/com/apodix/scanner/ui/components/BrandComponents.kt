package com.apodix.scanner.ui.components

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.graphics.vector.ImageVector
import coil.compose.SubcomposeAsyncImage
import coil.compose.SubcomposeAsyncImageContent
import com.apodix.scanner.domain.model.ReceiptCategory
import com.apodix.scanner.theme.NavyPrimary

/**
 * Brand logo with a category-icon fallback. Prefers a bundled local drawable (instant,
 * offline, high quality); otherwise loads the online favicon via Coil. Uses
 * SubcomposeAsyncImage so the request actually starts (rememberAsyncImagePainter would
 * deadlock here because the image is only drawn in the success branch).
 */
@Composable
fun BrandLogo(logoUrl: String?, logoRes: Int?, category: ReceiptCategory, size: Int = 56) {
    val fallback: @Composable () -> Unit = {
        Icon(
            imageVector = category.icon,
            contentDescription = null,
            tint = category.color,
            modifier = Modifier.size((size / 2).dp)
        )
    }
    Box(
        modifier = Modifier
            .size(size.dp)
            .clip(RoundedCornerShape(14.dp))
            .background(if (logoRes != null || logoUrl != null) Color.White else category.color.copy(alpha = 0.15f))
            .border(BorderStroke(1.dp, category.color.copy(alpha = 0.25f)), RoundedCornerShape(14.dp)),
        contentAlignment = Alignment.Center
    ) {
        val imgSize = (size - 12).dp
        when {
            logoRes != null -> Image(
                painter = painterResource(id = logoRes),
                contentDescription = null,
                modifier = Modifier.size(imgSize).clip(RoundedCornerShape(10.dp)),
                contentScale = ContentScale.Fit
            )
            logoUrl != null -> SubcomposeAsyncImage(
                model = logoUrl,
                contentDescription = null,
                modifier = Modifier.size(imgSize).clip(RoundedCornerShape(10.dp)),
                contentScale = ContentScale.Fit,
                loading = { fallback() },
                error = { fallback() },
                success = { SubcomposeAsyncImageContent() }
            )
            else -> fallback()
        }
    }
}

/** A labeled analysis row: icon + label on the left, value right-aligned. */
@Composable
fun AnalysisRow(icon: ImageVector, label: String, value: String) {
    Row(modifier = Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
        Icon(icon, contentDescription = null, tint = NavyPrimary, modifier = Modifier.size(20.dp))
        Spacer(Modifier.width(10.dp))
        Text(
            text = label,
            fontSize = 14.sp,
            color = MaterialTheme.colorScheme.onSurfaceVariant
        )
        Spacer(Modifier.width(12.dp))
        Text(
            text = value,
            fontSize = 15.sp,
            fontWeight = FontWeight.SemiBold,
            color = MaterialTheme.colorScheme.onSurface,
            textAlign = TextAlign.End,
            maxLines = 2,
            modifier = Modifier.weight(1f)
        )
    }
}
