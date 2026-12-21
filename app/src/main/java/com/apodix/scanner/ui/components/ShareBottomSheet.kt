package com.apodix.scanner.ui.components

import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.graphics.drawable.Drawable
import android.net.Uri
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Share
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.FileProvider
import coil.compose.rememberAsyncImagePainter
import com.apodix.scanner.R
import java.io.File

data class ShareAppInfo(
    val packageName: String,
    val className: String,
    val label: String,
    val icon: Drawable?
)

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ShareBottomSheet(
    pdfPath: String,
    onDismiss: () -> Unit
) {
    val context = LocalContext.current
    val pm = context.packageManager

    // Query installed apps dynamically that can accept a PDF share intent
    val installedApps = remember {
        val list = mutableListOf<ShareAppInfo>()
        val shareIntent = Intent(Intent.ACTION_SEND).apply {
            type = "application/pdf"
        }
        
        try {
            val resolveInfos = pm.queryIntentActivities(shareIntent, PackageManager.MATCH_DEFAULT_ONLY)
            val seen = mutableSetOf<String>()
            
            for (ri in resolveInfos) {
                val pkg = ri.activityInfo.packageName
                val cls = ri.activityInfo.name
                
                // Skip our own app
                if (pkg == context.packageName) continue
                
                val label = ri.loadLabel(pm).toString()
                val icon = ri.loadIcon(pm)
                val key = "$pkg/$label"
                
                if (!seen.contains(key)) {
                    seen.add(key)
                    list.add(ShareAppInfo(pkg, cls, label, icon))
                }
            }
        } catch (e: Exception) {
            e.printStackTrace()
        }
        list
    }

    val file = remember(pdfPath) { File(pdfPath) }
    val fileUri = remember(file) {
        try {
            FileProvider.getUriForFile(context, "${context.packageName}.fileprovider", file)
        } catch (e: Exception) {
            Uri.EMPTY
        }
    }

    ModalBottomSheet(
        onDismissRequest = onDismiss,
        sheetState = rememberModalBottomSheetState(skipPartiallyExpanded = true),
        containerColor = MaterialTheme.colorScheme.surface,
        shape = RoundedCornerShape(topStart = 24.dp, topEnd = 24.dp)
    ) {
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .navigationBarsPadding()
                .padding(horizontal = 20.dp, vertical = 10.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Text(
                text = stringResource(id = R.string.share_title),
                style = MaterialTheme.typography.titleMedium.copy(
                    color = MaterialTheme.colorScheme.primary,
                    fontWeight = FontWeight.Bold,
                    fontSize = 20.sp
                ),
                modifier = Modifier.padding(bottom = 20.dp)
            )

            LazyVerticalGrid(
                columns = GridCells.Fixed(3),
                verticalArrangement = Arrangement.spacedBy(16.dp),
                horizontalArrangement = Arrangement.spacedBy(16.dp),
                modifier = Modifier.fillMaxWidth()
            ) {
                items(installedApps) { app ->
                    ShareAppItem(
                        icon = app.icon,
                        label = app.label,
                        onClick = {
                            shareToSpecificApp(context, app.packageName, app.className, fileUri)
                            onDismiss()
                        }
                    )
                }
                
                // Generic share option using system chooser
                item {
                    ShareAppItem(
                        imageVector = Icons.Default.Share,
                        label = stringResource(id = R.string.share_other),
                        onClick = {
                            shareGeneric(context, fileUri)
                            onDismiss()
                        }
                    )
                }
            }
            Spacer(modifier = Modifier.height(24.dp))
        }
    }
}

@Composable
fun ShareAppItem(
    icon: Drawable? = null,
    imageVector: ImageVector? = null,
    label: String,
    onClick: () -> Unit
) {
    Column(
        modifier = Modifier
            .clip(RoundedCornerShape(12.dp))
            .clickable(onClick = onClick)
            .padding(8.dp),
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        if (icon != null) {
            Image(
                painter = rememberAsyncImagePainter(model = icon),
                contentDescription = label,
                modifier = Modifier
                    .size(56.dp)
                    .clip(RoundedCornerShape(12.dp))
            )
        } else if (imageVector != null) {
            Box(
                modifier = Modifier
                    .size(56.dp)
                    .clip(RoundedCornerShape(12.dp))
                    .background(MaterialTheme.colorScheme.primary.copy(alpha = 0.15f)),
                contentAlignment = Alignment.Center
            ) {
                Icon(
                    imageVector = imageVector,
                    contentDescription = label,
                    tint = MaterialTheme.colorScheme.primary,
                    modifier = Modifier.size(28.dp)
                )
            }
        }
        
        Spacer(modifier = Modifier.height(8.dp))
        
        Text(
            text = label,
            style = MaterialTheme.typography.bodyMedium.copy(
                fontSize = 14.sp,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            ),
            textAlign = TextAlign.Center,
            maxLines = 1
        )
    }
}

private fun shareToSpecificApp(context: Context, packageName: String, className: String, fileUri: Uri) {
    try {
        val shareIntent = Intent(Intent.ACTION_SEND).apply {
            type = "application/pdf"
            putExtra(Intent.EXTRA_STREAM, fileUri)
            setClassName(packageName, className)
            addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        }
        context.startActivity(shareIntent)
    } catch (e: Exception) {
        e.printStackTrace()
        // Fallback to generic share if specific fails
        shareGeneric(context, fileUri)
    }
}

private fun shareGeneric(context: Context, fileUri: Uri) {
    try {
        val shareIntent = Intent(Intent.ACTION_SEND).apply {
            type = "application/pdf"
            putExtra(Intent.EXTRA_STREAM, fileUri)
            addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        }
        context.startActivity(Intent.createChooser(shareIntent, "Κοινοποίηση PDF"))
    } catch (e: Exception) {
        e.printStackTrace()
    }
}
