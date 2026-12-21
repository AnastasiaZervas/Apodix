package com.apodix.scanner.ui.preview

import androidx.compose.animation.*
import androidx.compose.animation.core.*
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import com.apodix.scanner.R
import com.apodix.scanner.domain.model.ReceiptCategory
import androidx.compose.ui.platform.LocalHapticFeedback
import androidx.compose.ui.hapticfeedback.HapticFeedbackType
import com.apodix.scanner.scanner.ImageEnhancer
import com.apodix.scanner.theme.*
import com.apodix.scanner.ui.components.ShareBottomSheet
import com.apodix.scanner.ui.components.BrandLogo
import com.apodix.scanner.ui.components.AnalysisRow
import com.apodix.scanner.domain.model.GreekBrandDatabase
import com.apodix.scanner.domain.model.BrandLogos
import java.io.File
import java.util.Locale

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun PreviewScreen(
    onNavigateToLibrary: () -> Unit,
    onNavigateToManualCrop: () -> Unit,
    onNavigateBack: () -> Unit,
    viewModel: PreviewViewModel = hiltViewModel()
) {
    val context         = LocalContext.current
    val haptic          = LocalHapticFeedback.current
    val enhancedBitmap  by viewModel.enhancedBitmap.collectAsState()
    val filterType      by viewModel.filterType.collectAsState()
    val isOcrProcessing by viewModel.isOcrProcessing.collectAsState()
    val isSaving        by viewModel.isSaving.collectAsState()
    val description     by viewModel.description.collectAsState()
    val amount          by viewModel.amount.collectAsState()
    val selectedCategory by viewModel.selectedCategory.collectAsState()
    val receiptItems    by viewModel.receiptItems.collectAsState()
    val storeName       by viewModel.storeName.collectAsState()
    val brand           by viewModel.brand.collectAsState()
    val payment         by viewModel.paymentMethod.collectAsState()
    val txnDate         by viewModel.transactionDate.collectAsState()
    val vat             by viewModel.vatAmount.collectAsState()

    var editMode          by remember { mutableStateOf(false) }
    var showCategoryMenu  by remember { mutableStateOf(false) }
    var showShareSheet    by remember { mutableStateOf(false) }
    var savedPdfPath      by remember { mutableStateOf<String?>(null) }
    var showSuccessOverlay by remember { mutableStateOf(false) }

    LaunchedEffect(Unit) { viewModel.loadCroppedImage() }

    Scaffold(
        topBar = {
            TopAppBar(
                title = {
                    Text(
                        text = stringResource(id = R.string.title_preview),
                        fontWeight = FontWeight.Bold,
                        color = Color.White,
                        fontSize = 20.sp
                    )
                },
                navigationIcon = {
                    IconButton(onClick = onNavigateBack) {
                        Icon(Icons.Rounded.ArrowBack, contentDescription = "Πίσω", tint = Color.White)
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = NavyPrimary)
            )
        }
    ) { padding ->
        Box(
            modifier = Modifier
                .fillMaxSize()
                .background(MaterialTheme.colorScheme.background)
                .padding(padding)
        ) {
            Column(modifier = Modifier
                .fillMaxSize()
                .verticalScroll(rememberScrollState())) {

                // ── Receipt image (height tracks aspect ratio → no black bars) ──
                val bmp0 = enhancedBitmap
                val previewAspect = if (bmp0 != null && bmp0.height > 0)
                    bmp0.width.toFloat() / bmp0.height else 0.7f
                BoxWithConstraints(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(Color(0xFF0D1117)),
                    contentAlignment = Alignment.Center
                ) {
                    val imgHeight = (maxWidth / previewAspect).coerceIn(180.dp, 400.dp)
                    val bmp = enhancedBitmap
                    if (bmp != null) {
                        Crossfade(targetState = bmp, label = "filter") { b ->
                            Image(
                                bitmap = b.asImageBitmap(),
                                contentDescription = "Απόδειξη",
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .height(imgHeight),
                                contentScale = ContentScale.Fit
                            )
                        }
                    } else {
                        Box(Modifier.height(260.dp), contentAlignment = Alignment.Center) {
                            CircularProgressIndicator(color = GoldSecondary)
                        }
                    }
                }

                // ── Filter selector ───────────────────────────────────────────
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(MaterialTheme.colorScheme.surface)
                        .padding(horizontal = 20.dp, vertical = 10.dp),
                    horizontalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    FilterPill(
                        text = stringResource(R.string.filter_original),
                        selected = filterType == ImageEnhancer.FilterType.ORIGINAL,
                        onClick = { viewModel.applyFilter(ImageEnhancer.FilterType.ORIGINAL) }
                    )
                    FilterPill(
                        text = stringResource(R.string.filter_bw),
                        selected = filterType == ImageEnhancer.FilterType.BW,
                        onClick = { viewModel.applyFilter(ImageEnhancer.FilterType.BW) }
                    )
                    FilterPill(
                        text = stringResource(R.string.filter_bright),
                        selected = filterType == ImageEnhancer.FilterType.BRIGHT,
                        onClick = { viewModel.applyFilter(ImageEnhancer.FilterType.BRIGHT) }
                    )
                    Spacer(Modifier.weight(1f))
                    // Manual re-crop fallback
                    Box(
                        modifier = Modifier
                            .clip(RoundedCornerShape(50.dp))
                            .background(MaterialTheme.colorScheme.surfaceVariant)
                            .clickable { onNavigateToManualCrop() }
                            .padding(horizontal = 12.dp, vertical = 8.dp),
                        contentAlignment = Alignment.Center
                    ) {
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Icon(Icons.Rounded.Crop, null, modifier = Modifier.size(16.dp), tint = MaterialTheme.colorScheme.onSurfaceVariant)
                            Spacer(Modifier.width(4.dp))
                            Text("Περικοπή", fontSize = 13.sp, fontWeight = FontWeight.SemiBold, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                    }
                }

                // ── OCR processing indicator ──────────────────────────────────
                AnimatedVisibility(
                    visible = isOcrProcessing,
                    enter = fadeIn() + expandVertically(),
                    exit  = fadeOut() + shrinkVertically()
                ) {
                    Box(Modifier.padding(top = 12.dp)) { OcrLoadingCard() }
                }

                // ── Info card (read-only by default) ──────────────────────────
                AnimatedVisibility(
                    visible = !isOcrProcessing,
                    enter = fadeIn(tween(400)) + slideInVertically(tween(400)) { it / 2 }
                ) {
                    // Top spacing lives inside the block so there is no permanent gap below the filters
                    Column(Modifier.padding(horizontal = 16.dp).padding(top = 14.dp)) {
                        // Header row: "Ανάλυση Απόδειξης" + edit toggle
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.SpaceBetween
                        ) {
                            Text(
                                "Ανάλυση Απόδειξης",
                                style = MaterialTheme.typography.titleMedium.copy(
                                    fontWeight = FontWeight.Bold,
                                    color = MaterialTheme.colorScheme.onBackground
                                )
                            )
                            TextButton(onClick = { editMode = !editMode }) {
                                Icon(
                                    if (editMode) Icons.Rounded.Check else Icons.Rounded.Edit,
                                    contentDescription = null,
                                    modifier = Modifier.size(18.dp),
                                    tint = NavyPrimary
                                )
                                Spacer(Modifier.width(4.dp))
                                Text(
                                    if (editMode) "Τέλος" else "Επεξεργασία",
                                    color = NavyPrimary,
                                    fontSize = 14.sp
                                )
                            }
                        }

                        Spacer(Modifier.height(8.dp))

                        Card(
                            shape = RoundedCornerShape(20.dp),
                            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
                            elevation = CardDefaults.cardElevation(3.dp),
                            modifier = Modifier.fillMaxWidth()
                        ) {
                            Column(Modifier.padding(20.dp), verticalArrangement = Arrangement.spacedBy(16.dp)) {

                                // Brand header: logo + store name (when a store was recognized)
                                if (storeName != null) {
                                    val logoRes = remember(brand) { BrandLogos.resFor(brand) }
                                    val logoUrl = remember(brand) { GreekBrandDatabase.logoUrl(brand?.domain) }
                                    Row(verticalAlignment = Alignment.CenterVertically) {
                                        BrandLogo(logoUrl = logoUrl, logoRes = logoRes, category = selectedCategory)
                                        Spacer(Modifier.width(14.dp))
                                        Text(
                                            text = storeName ?: "",
                                            fontSize = 22.sp,
                                            fontWeight = FontWeight.ExtraBold,
                                            color = MaterialTheme.colorScheme.onSurface,
                                            maxLines = 2,
                                            modifier = Modifier.weight(1f)
                                        )
                                    }
                                    HorizontalDivider(color = MaterialTheme.colorScheme.outlineVariant)
                                }

                                // Category row
                                InfoRow(
                                    icon = {
                                        Box(
                                            modifier = Modifier
                                                .size(40.dp)
                                                .clip(RoundedCornerShape(10.dp))
                                                .background(selectedCategory.color.copy(alpha = 0.14f)),
                                            contentAlignment = Alignment.Center
                                        ) {
                                            Icon(
                                                selectedCategory.icon,
                                                contentDescription = null,
                                                tint = selectedCategory.color,
                                                modifier = Modifier.size(22.dp)
                                            )
                                        }
                                    },
                                    label = "Κατηγορία",
                                    value = null
                                ) {
                                    if (editMode) {
                                        Box {
                                            Row(
                                                modifier = Modifier
                                                    .clip(RoundedCornerShape(8.dp))
                                                    .clickable { showCategoryMenu = true }
                                                    .border(1.dp, MaterialTheme.colorScheme.outline, RoundedCornerShape(8.dp))
                                                    .padding(horizontal = 12.dp, vertical = 8.dp),
                                                verticalAlignment = Alignment.CenterVertically
                                            ) {
                                                Text(selectedCategory.displayName, fontSize = 16.sp, fontWeight = FontWeight.Medium)
                                                Spacer(Modifier.width(6.dp))
                                                Icon(Icons.Rounded.ArrowDropDown, null, modifier = Modifier.size(18.dp))
                                            }
                                            DropdownMenu(
                                                expanded = showCategoryMenu,
                                                onDismissRequest = { showCategoryMenu = false }
                                            ) {
                                                ReceiptCategory.entries.forEach { cat ->
                                                    DropdownMenuItem(
                                                        text = {
                                                            Row(verticalAlignment = Alignment.CenterVertically) {
                                                                Icon(cat.icon, null, tint = cat.color, modifier = Modifier.size(20.dp))
                                                                Spacer(Modifier.width(10.dp))
                                                                Text(cat.displayName, fontSize = 16.sp)
                                                            }
                                                        },
                                                        onClick = {
                                                            viewModel.selectedCategory.value = cat
                                                            showCategoryMenu = false
                                                        }
                                                    )
                                                }
                                            }
                                        }
                                    } else {
                                        Text(
                                            selectedCategory.displayName,
                                            fontSize = 17.sp,
                                            fontWeight = FontWeight.SemiBold,
                                            color = selectedCategory.color
                                        )
                                    }
                                }

                                HorizontalDivider(color = MaterialTheme.colorScheme.outlineVariant)

                                // Description row
                                InfoRow(
                                    icon = {
                                        Box(
                                            modifier = Modifier
                                                .size(40.dp)
                                                .clip(RoundedCornerShape(10.dp))
                                                .background(NavyPrimary.copy(alpha = 0.10f)),
                                            contentAlignment = Alignment.Center
                                        ) {
                                            Icon(Icons.Rounded.Description, null, tint = NavyPrimary, modifier = Modifier.size(22.dp))
                                        }
                                    },
                                    label = "Περιγραφή",
                                    value = null
                                ) {
                                    if (editMode) {
                                        OutlinedTextField(
                                            value = description,
                                            onValueChange = { viewModel.description.value = it },
                                            modifier = Modifier.fillMaxWidth(),
                                            singleLine = true,
                                            textStyle = LocalTextStyle.current.copy(fontSize = 16.sp),
                                            colors = OutlinedTextFieldDefaults.colors(focusedBorderColor = NavyPrimary)
                                        )
                                    } else {
                                        Text(
                                            description.ifBlank { "—" },
                                            fontSize = 17.sp,
                                            fontWeight = FontWeight.Medium,
                                            color = MaterialTheme.colorScheme.onSurface
                                        )
                                    }
                                }

                                HorizontalDivider(color = MaterialTheme.colorScheme.outlineVariant)

                                // Amount row
                                InfoRow(
                                    icon = {
                                        Box(
                                            modifier = Modifier
                                                .size(40.dp)
                                                .clip(RoundedCornerShape(10.dp))
                                                .background(SuccessGreen.copy(alpha = 0.12f)),
                                            contentAlignment = Alignment.Center
                                        ) {
                                            Icon(Icons.Rounded.EuroSymbol, null, tint = SuccessGreen, modifier = Modifier.size(22.dp))
                                        }
                                    },
                                    label = "Ποσό",
                                    value = null
                                ) {
                                    if (editMode) {
                                        OutlinedTextField(
                                            value = amount,
                                            onValueChange = { viewModel.amount.value = it },
                                            modifier = Modifier.width(160.dp),
                                            singleLine = true,
                                            prefix = { Text("€ ", fontWeight = FontWeight.Bold) },
                                            textStyle = LocalTextStyle.current.copy(fontSize = 20.sp, fontWeight = FontWeight.Bold),
                                            colors = OutlinedTextFieldDefaults.colors(focusedBorderColor = NavyPrimary)
                                        )
                                    } else {
                                        val displayAmount = amount.toDoubleOrNull()
                                            ?.let { String.format(java.util.Locale("el", "GR"), "€ %.2f", it) }
                                            ?: "—"
                                        Text(
                                            displayAmount,
                                            fontSize = 26.sp,
                                            fontWeight = FontWeight.ExtraBold,
                                            color = NavyPrimary
                                        )
                                    }
                                }

                                // Extra analysis rows (payment / transaction date / VAT)
                                if (payment != null || txnDate != null || vat != null) {
                                    HorizontalDivider(color = MaterialTheme.colorScheme.outlineVariant)
                                    txnDate?.let { AnalysisRow(Icons.Rounded.CalendarMonth, "Ημερομηνία συναλλαγής", it) }
                                    payment?.let { AnalysisRow(Icons.Rounded.CreditCard, "Τρόπος πληρωμής", it) }
                                    vat?.let { AnalysisRow(Icons.Rounded.Percent, "ΦΠΑ", String.format(Locale("el", "GR"), "€%.2f", it)) }
                                }

                                // Product breakdown (if available)
                                if (receiptItems.isNotEmpty()) {
                                    HorizontalDivider(color = MaterialTheme.colorScheme.outlineVariant)
                                    Text(
                                        "Προϊόντα (${receiptItems.size})",
                                        style = MaterialTheme.typography.labelLarge.copy(
                                            color = MaterialTheme.colorScheme.onSurfaceVariant
                                        )
                                    )
                                    receiptItems.take(5).forEach { item ->
                                        Row(
                                            Modifier.fillMaxWidth(),
                                            horizontalArrangement = Arrangement.SpaceBetween
                                        ) {
                                            Text(
                                                item.name,
                                                modifier = Modifier.weight(1f),
                                                fontSize = 15.sp,
                                                color = MaterialTheme.colorScheme.onSurface
                                            )
                                            Text(
                                                String.format(java.util.Locale("el", "GR"), "€ %.2f", item.price),
                                                fontSize = 15.sp,
                                                fontWeight = FontWeight.SemiBold,
                                                color = MaterialTheme.colorScheme.onSurface
                                            )
                                        }
                                    }
                                    if (receiptItems.size > 5) {
                                        Text(
                                            "+${receiptItems.size - 5} ακόμα",
                                            fontSize = 13.sp,
                                            color = MaterialTheme.colorScheme.onSurfaceVariant
                                        )
                                    }
                                }
                            }
                        }

                        Spacer(Modifier.height(24.dp))

                        // ── Action buttons ────────────────────────────────────
                        Button(
                            onClick = {
                                haptic.performHapticFeedback(HapticFeedbackType.LongPress)
                                viewModel.saveReceipt { showSuccessOverlay = true }
                            },
                            modifier = Modifier
                                .fillMaxWidth()
                                .height(56.dp),
                            shape = RoundedCornerShape(16.dp),
                            colors = ButtonDefaults.buttonColors(containerColor = NavyPrimary),
                            elevation = ButtonDefaults.buttonElevation(4.dp)
                        ) {
                            Icon(Icons.Rounded.Save, null, modifier = Modifier.size(22.dp))
                            Spacer(Modifier.width(10.dp))
                            Text(stringResource(R.string.action_save), fontSize = 17.sp, fontWeight = FontWeight.Bold)
                        }

                        Spacer(Modifier.height(10.dp))

                        OutlinedButton(
                            onClick = {
                                viewModel.saveReceipt {
                                    val dir = File(context.getExternalFilesDir(null), "Receipts")
                                    val files = dir.listFiles()?.sortedByDescending { it.lastModified() }
                                    if (!files.isNullOrEmpty()) {
                                        savedPdfPath = files.first().absolutePath
                                        showShareSheet = true
                                    }
                                }
                            },
                            modifier = Modifier
                                .fillMaxWidth()
                                .height(56.dp),
                            shape = RoundedCornerShape(16.dp),
                            border = BorderStroke(2.dp, NavyPrimary)
                        ) {
                            Icon(Icons.Rounded.Share, null, tint = NavyPrimary, modifier = Modifier.size(22.dp))
                            Spacer(Modifier.width(10.dp))
                            Text(stringResource(R.string.action_share), fontSize = 17.sp, fontWeight = FontWeight.Bold, color = NavyPrimary)
                        }

                        Spacer(Modifier.height(32.dp))
                    }
                }
            }

            // ── Saving overlay ────────────────────────────────────────────────
            if (isSaving) {
                Box(
                    Modifier
                        .fillMaxSize()
                        .background(Color.Black.copy(alpha = 0.45f)),
                    contentAlignment = Alignment.Center
                ) {
                    Card(shape = RoundedCornerShape(20.dp)) {
                        Column(
                            Modifier.padding(32.dp),
                            horizontalAlignment = Alignment.CenterHorizontally
                        ) {
                            CircularProgressIndicator(color = NavyPrimary, strokeWidth = 3.dp)
                            Spacer(Modifier.height(16.dp))
                            Text("Αποθήκευση...", fontSize = 16.sp, fontWeight = FontWeight.Medium)
                        }
                    }
                }
            }

            // ── Success overlay ───────────────────────────────────────────────
            AnimatedVisibility(
                visible = showSuccessOverlay,
                enter = fadeIn(tween(300)),
                exit  = fadeOut(tween(300))
            ) {
                Box(
                    modifier = Modifier
                        .fillMaxSize()
                        .background(
                            Brush.verticalGradient(listOf(NavyDark, Color(0xFF0A1628)))
                        )
                        .clickable {
                            showSuccessOverlay = false
                            onNavigateToLibrary()
                        },
                    contentAlignment = Alignment.Center
                ) {
                    Column(
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.Center,
                        modifier = Modifier.padding(40.dp)
                    ) {
                        val scale by rememberInfiniteTransition(label = "pulse").animateFloat(
                            1f, 1.08f,
                            infiniteRepeatable(tween(900), RepeatMode.Reverse),
                            label = "s"
                        )
                        Box(
                            modifier = Modifier
                                .size((90 * scale).dp)
                                .clip(CircleShape)
                                .background(SuccessGreen.copy(alpha = 0.2f)),
                            contentAlignment = Alignment.Center
                        ) {
                            Icon(
                                Icons.Rounded.CheckCircle,
                                contentDescription = null,
                                tint = SuccessGreen,
                                modifier = Modifier.size(64.dp)
                            )
                        }
                        Spacer(Modifier.height(28.dp))
                        Text(
                            stringResource(R.string.success_saved),
                            fontSize = 24.sp,
                            fontWeight = FontWeight.ExtraBold,
                            color = Color.White,
                            textAlign = TextAlign.Center
                        )
                        Spacer(Modifier.height(12.dp))
                        Text(
                            "Πατήστε οπουδήποτε για να συνεχίσετε",
                            fontSize = 15.sp,
                            color = Color.White.copy(alpha = 0.6f),
                            textAlign = TextAlign.Center
                        )
                    }
                }
            }

            // ── Share sheet ───────────────────────────────────────────────────
            val pdfPath = savedPdfPath
            if (showShareSheet && pdfPath != null) {
                ShareBottomSheet(pdfPath = pdfPath, onDismiss = { showShareSheet = false })
            }
        }
    }
}

@Composable
private fun FilterPill(text: String, selected: Boolean, onClick: () -> Unit) {
    val bg    = if (selected) NavyPrimary else MaterialTheme.colorScheme.surfaceVariant
    val textC = if (selected) Color.White  else MaterialTheme.colorScheme.onSurfaceVariant

    Box(
        modifier = Modifier
            .clip(RoundedCornerShape(50.dp))
            .background(bg)
            .clickable(onClick = onClick)
            .padding(horizontal = 18.dp, vertical = 8.dp),
        contentAlignment = Alignment.Center
    ) {
        Text(text, color = textC, fontSize = 14.sp, fontWeight = FontWeight.SemiBold)
    }
}

@Composable
private fun InfoRow(
    icon: @Composable () -> Unit,
    label: String,
    value: String?,
    content: (@Composable () -> Unit)? = null
) {
    Row(verticalAlignment = Alignment.CenterVertically) {
        icon()
        Spacer(Modifier.width(14.dp))
        Column(Modifier.weight(1f)) {
            Text(
                label,
                style = MaterialTheme.typography.labelMedium.copy(
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            )
            Spacer(Modifier.height(3.dp))
            if (value != null) {
                Text(value, fontSize = 17.sp, fontWeight = FontWeight.Medium)
            } else {
                content?.invoke()
            }
        }
    }
}

@Composable
private fun OcrLoadingCard() {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 4.dp),
        shape = RoundedCornerShape(16.dp),
        colors = CardDefaults.cardColors(containerColor = NavyPrimary.copy(alpha = 0.06f)),
        elevation = CardDefaults.cardElevation(0.dp)
    ) {
        Row(
            Modifier.padding(18.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            CircularProgressIndicator(modifier = Modifier.size(22.dp), color = NavyPrimary, strokeWidth = 2.5.dp)
            Spacer(Modifier.width(14.dp))
            Column {
                Text(stringResource(R.string.processing_ocr), fontWeight = FontWeight.SemiBold, fontSize = 16.sp)
                Text("Ανάλυση ελληνικού κειμένου...", fontSize = 13.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
    }
}
