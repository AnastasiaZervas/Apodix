package com.apodix.scanner.ui.detail

import android.content.Context
import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.detectTransformGestures
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.FileProvider
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.compose.foundation.border
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.graphics.vector.ImageVector
import coil.compose.SubcomposeAsyncImage
import coil.compose.SubcomposeAsyncImageContent
import coil.compose.rememberAsyncImagePainter
import com.apodix.scanner.R
import com.apodix.scanner.domain.model.ReceiptCategory
import com.apodix.scanner.theme.*
import com.apodix.scanner.ui.components.ShareBottomSheet
import com.apodix.scanner.ui.components.BrandLogo
import com.apodix.scanner.ui.components.AnalysisRow
import java.io.File
import java.text.SimpleDateFormat
import java.util.*

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun DetailScreen(
    receiptId: Long,
    onNavigateBack: () -> Unit,
    viewModel: DetailViewModel = hiltViewModel()
) {
    val context = LocalContext.current
    val haptic = androidx.compose.ui.platform.LocalHapticFeedback.current
    val receipt by viewModel.receipt.collectAsState()

    var showShareSheet by remember { mutableStateOf(false) }
    var showDeleteConfirm by remember { mutableStateOf(false) }

    // Pinch-to-zoom image states
    var scale by remember { mutableStateOf(1f) }
    var offset by remember { mutableStateOf(Offset.Zero) }

    LaunchedEffect(key1 = receiptId) {
        viewModel.loadReceipt(receiptId)
    }

    if (showDeleteConfirm) {
        AlertDialog(
            onDismissRequest = { showDeleteConfirm = false },
            title = { Text(stringResource(R.string.delete_confirm_title), fontSize = 20.sp, fontWeight = FontWeight.Bold) },
            text = { Text(stringResource(R.string.delete_confirm_msg), fontSize = 16.sp) },
            confirmButton = {
                TextButton(onClick = {
                    haptic.performHapticFeedback(androidx.compose.ui.hapticfeedback.HapticFeedbackType.LongPress)
                    viewModel.deleteReceipt(onNavigateBack)
                    showDeleteConfirm = false
                }) {
                    Text(stringResource(R.string.action_delete), color = ErrorRed, fontSize = 16.sp, fontWeight = FontWeight.Bold)
                }
            },
            dismissButton = {
                TextButton(onClick = { showDeleteConfirm = false }) {
                    Text(stringResource(R.string.action_cancel), color = NavyPrimary, fontSize = 16.sp)
                }
            }
        )
    }

    Scaffold(
        topBar = {
            CenterAlignedTopAppBar(
                title = {
                    Text(
                        text = stringResource(id = R.string.title_detail),
                        fontWeight = FontWeight.Bold,
                        color = Color.White,
                        fontSize = 20.sp
                    )
                },
                navigationIcon = {
                    IconButton(onClick = onNavigateBack) {
                        Icon(
                            imageVector = Icons.Rounded.ArrowBack,
                            contentDescription = "Πίσω",
                            tint = Color.White
                        )
                    }
                },
                actions = {
                    IconButton(onClick = { showDeleteConfirm = true }) {
                        Icon(
                            imageVector = Icons.Rounded.Delete,
                            contentDescription = "Διαγραφή",
                            tint = Color.White
                        )
                    }
                },
                colors = TopAppBarDefaults.centerAlignedTopAppBarColors(
                    containerColor = NavyPrimary
                )
            )
        }
    ) { paddingValues ->
        val currentReceipt = receipt
        if (currentReceipt != null) {
            val category = remember(currentReceipt.category) { ReceiptCategory.fromId(currentReceipt.category) }
            val dateString = remember(currentReceipt.createdAt) {
                val calendar = Calendar.getInstance().apply { timeInMillis = currentReceipt.createdAt }
                val formatter = SimpleDateFormat("dd MMMM yyyy, HH:mm", Locale("el", "GR"))
                formatter.format(calendar.time)
            }

            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .background(MaterialTheme.colorScheme.background)
                    .padding(paddingValues)
                    .verticalScroll(rememberScrollState())
            ) {
                // Interactive pinch-to-zoom receipt image container.
                // Height tracks the image aspect ratio so landscape invoices don't leave
                // huge black bars (clamped so very tall portrait receipts stay reasonable).
                val imgAspect = remember(currentReceipt.imagePath) {
                    try {
                        val opts = android.graphics.BitmapFactory.Options().apply { inJustDecodeBounds = true }
                        android.graphics.BitmapFactory.decodeFile(currentReceipt.imagePath, opts)
                        if (opts.outWidth > 0 && opts.outHeight > 0)
                            opts.outWidth.toFloat() / opts.outHeight else 0.7f
                    } catch (e: Exception) { 0.7f }
                }
                BoxWithConstraints(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(Color.Black)
                        .pointerInput(Unit) {
                            detectTransformGestures { _, pan, zoom, _ ->
                                scale = (scale * zoom).coerceIn(1f, 5f)
                                offset = if (scale > 1f) offset + pan else Offset.Zero
                            }
                        },
                    contentAlignment = Alignment.Center
                ) {
                    val boxHeight = (maxWidth / imgAspect).coerceIn(200.dp, 560.dp)
                    val imgFile = File(currentReceipt.imagePath)
                    if (imgFile.exists()) {
                        Image(
                            painter = rememberAsyncImagePainter(model = imgFile),
                            contentDescription = "Receipt Image",
                            modifier = Modifier
                                .fillMaxWidth()
                                .height(boxHeight)
                                .graphicsLayer(
                                    scaleX = scale,
                                    scaleY = scale,
                                    translationX = offset.x,
                                    translationY = offset.y
                                ),
                            contentScale = androidx.compose.ui.layout.ContentScale.Fit
                        )
                    }
                }

                // ── Receipt analysis card ────────────────────────────────────────
                val ocr = currentReceipt.ocrText
                // Prefer the fields stored at save time; fall back to live parse for old receipts.
                val storeName = remember(currentReceipt) {
                    currentReceipt.storeName.ifBlank { null } ?: com.apodix.scanner.ocr.ReceiptParser.extractStoreNameOrGeneric(ocr)
                }
                val brand = remember(ocr) { com.apodix.scanner.ocr.ReceiptParser.matchBrand(ocr) }
                val logoRes = remember(ocr) { com.apodix.scanner.domain.model.BrandLogos.resFor(brand) }
                val logoUrl = remember(ocr) {
                    com.apodix.scanner.domain.model.GreekBrandDatabase.logoUrl(brand?.domain)
                }
                val txnDate = remember(ocr) { com.apodix.scanner.ocr.ReceiptParser.extractTransactionDate(ocr) }
                val payment = remember(currentReceipt) {
                    currentReceipt.paymentMethod.ifBlank { null } ?: com.apodix.scanner.ocr.ReceiptParser.extractPaymentMethod(ocr)
                }
                val vat = remember(currentReceipt) {
                    if (currentReceipt.vat > 0.0) currentReceipt.vat else com.apodix.scanner.ocr.ReceiptParser.extractVat(ocr)
                }
                val formattedAmount = remember(currentReceipt.amount) {
                    String.format(Locale("el", "GR"), "€%,.2f", currentReceipt.amount)
                }

                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(16.dp)
                        .clip(RoundedCornerShape(16.dp))
                        .background(MaterialTheme.colorScheme.surface)
                        .padding(16.dp),
                    verticalArrangement = Arrangement.spacedBy(14.dp)
                ) {
                    // Brand header: logo + store name + category chip
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        BrandLogo(logoUrl = logoUrl, logoRes = logoRes, category = category)
                        Spacer(Modifier.width(14.dp))
                        Column(Modifier.weight(1f)) {
                            Text(
                                text = storeName ?: currentReceipt.description,
                                fontSize = 22.sp,
                                fontWeight = FontWeight.ExtraBold,
                                color = MaterialTheme.colorScheme.onSurface,
                                maxLines = 2
                            )
                            Spacer(Modifier.height(4.dp))
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Icon(
                                    imageVector = category.icon,
                                    contentDescription = null,
                                    tint = category.color,
                                    modifier = Modifier.size(16.dp)
                                )
                                Spacer(Modifier.width(5.dp))
                                Text(
                                    text = category.displayName,
                                    fontSize = 14.sp,
                                    fontWeight = FontWeight.SemiBold,
                                    color = category.color
                                )
                            }
                        }
                    }

                    HorizontalDivider(color = MaterialTheme.colorScheme.outlineVariant)

                    // Analysis rows
                    AnalysisRow(Icons.Rounded.CalendarMonth, "Ημερομηνία συναλλαγής", txnDate ?: dateString)
                    if (storeName != null && currentReceipt.description.isNotBlank())
                        AnalysisRow(Icons.Rounded.Description, "Περιγραφή", currentReceipt.description)
                    if (payment != null)
                        AnalysisRow(Icons.Rounded.CreditCard, "Τρόπος πληρωμής", payment)
                    if (vat != null)
                        AnalysisRow(Icons.Rounded.Percent, "ΦΠΑ", String.format(Locale("el", "GR"), "€%.2f", vat))
                    AnalysisRow(Icons.Rounded.Schedule, "Σαρώθηκε", dateString)

                    HorizontalDivider(color = MaterialTheme.colorScheme.outlineVariant)

                    // Total amount
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Text(
                            text = "Συνολικό ποσό",
                            fontSize = 16.sp,
                            fontWeight = FontWeight.SemiBold,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                        Text(
                            text = formattedAmount,
                            fontSize = 30.sp,
                            fontWeight = FontWeight.ExtraBold,
                            color = SuccessGreen
                        )
                    }
                }

                // Product Analysis Card
                val parsedItems = remember(currentReceipt.itemsJson) {
                    com.apodix.scanner.ocr.ReceiptParser.deserializeItems(currentReceipt.itemsJson)
                }

                if (parsedItems.isNotEmpty()) {
                    val itemsTotal = remember(parsedItems) { parsedItems.sumOf { it.price } }
                    Column(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(horizontal = 16.dp, vertical = 8.dp)
                            .clip(RoundedCornerShape(16.dp))
                            .background(MaterialTheme.colorScheme.surface)
                            .padding(16.dp),
                        verticalArrangement = Arrangement.spacedBy(12.dp)
                    ) {
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Icon(
                                Icons.Rounded.ShoppingBasket,
                                contentDescription = null,
                                tint = NavyPrimary,
                                modifier = Modifier.size(22.dp)
                            )
                            Spacer(Modifier.width(8.dp))
                            Text(
                                text = "Ανάλυση Προϊόντων",
                                fontSize = 18.sp,
                                fontWeight = FontWeight.Bold,
                                color = MaterialTheme.colorScheme.onSurface
                            )
                            Spacer(Modifier.weight(1f))
                            Text(
                                text = "${parsedItems.size} είδη",
                                fontSize = 13.sp,
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                        }

                        HorizontalDivider(color = MaterialTheme.colorScheme.outlineVariant)

                        parsedItems.forEach { item ->
                            val visual = remember(item.name) {
                                com.apodix.scanner.domain.model.ProductIconMapper.visualFor(item.name)
                            }
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                verticalAlignment = Alignment.CenterVertically
                            ) {
                                Box(
                                    modifier = Modifier
                                        .size(40.dp)
                                        .clip(RoundedCornerShape(11.dp))
                                        .background(visual.color.copy(alpha = 0.14f)),
                                    contentAlignment = Alignment.Center
                                ) {
                                    Icon(
                                        visual.icon,
                                        contentDescription = null,
                                        tint = visual.color,
                                        modifier = Modifier.size(22.dp)
                                    )
                                }
                                Spacer(Modifier.width(12.dp))
                                Column(Modifier.weight(1f)) {
                                    Text(
                                        text = item.name,
                                        color = MaterialTheme.colorScheme.onSurface,
                                        fontSize = 16.sp,
                                        fontWeight = FontWeight.Medium,
                                        maxLines = 2
                                    )
                                    if (item.quantity > 1.0) {
                                        Text(
                                            text = buildString {
                                                append(formatQty(item.quantity))
                                                append(" × ")
                                                append(String.format(java.util.Locale("el", "GR"), "€%.2f", item.unitPrice))
                                            },
                                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                                            fontSize = 13.sp
                                        )
                                    }
                                }
                                Spacer(Modifier.width(8.dp))
                                Text(
                                    text = String.format(java.util.Locale("el", "GR"), "€%.2f", item.price),
                                    color = NavyPrimary,
                                    fontSize = 16.sp,
                                    fontWeight = FontWeight.Bold
                                )
                            }
                        }

                        HorizontalDivider(color = MaterialTheme.colorScheme.outlineVariant)

                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceBetween
                        ) {
                            Text(
                                text = "Σύνολο προϊόντων",
                                fontSize = 15.sp,
                                fontWeight = FontWeight.SemiBold,
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                            Text(
                                text = String.format(java.util.Locale("el", "GR"), "€%.2f", itemsTotal),
                                fontSize = 16.sp,
                                fontWeight = FontWeight.Bold,
                                color = MaterialTheme.colorScheme.onSurface
                            )
                        }
                    }
                }

                // Action Buttons Row (Share PDF, View PDF)
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 16.dp, vertical = 12.dp),
                    horizontalArrangement = Arrangement.spacedBy(16.dp)
                ) {
                    // Share Button
                    OutlinedButton(
                        onClick = { showShareSheet = true },
                        shape = RoundedCornerShape(12.dp),
                        modifier = Modifier
                            .weight(1f)
                            .height(56.dp),
                        border = BorderStroke(2.dp, NavyPrimary),
                        colors = ButtonDefaults.outlinedButtonColors(contentColor = NavyPrimary)
                    ) {
                        Icon(
                            imageVector = Icons.Rounded.Share,
                            contentDescription = "Share",
                            tint = NavyPrimary,
                            modifier = Modifier.size(22.dp)
                        )
                        Spacer(modifier = Modifier.width(8.dp))
                        Text(
                            text = stringResource(id = R.string.action_share),
                            fontSize = 16.sp,
                            fontWeight = FontWeight.Bold
                        )
                    }

                    // Open PDF Button
                    Button(
                        onClick = {
                            openPdfFile(context, File(currentReceipt.pdfPath))
                        },
                        shape = RoundedCornerShape(12.dp),
                        modifier = Modifier
                            .weight(1f)
                            .height(56.dp),
                        colors = ButtonDefaults.buttonColors(containerColor = NavyPrimary)
                    ) {
                        Icon(
                            imageVector = Icons.Rounded.PictureAsPdf,
                            contentDescription = "PDF",
                            tint = Color.White,
                            modifier = Modifier.size(22.dp)
                        )
                        Spacer(modifier = Modifier.width(8.dp))
                        Text(
                            text = stringResource(id = R.string.action_open_pdf),
                            fontSize = 16.sp,
                            fontWeight = FontWeight.Bold,
                            color = Color.White
                        )
                    }
                }
                Spacer(modifier = Modifier.height(24.dp))
            }

            // Custom Share Sheet BottomSheet
            if (showShareSheet) {
                ShareBottomSheet(
                    pdfPath = currentReceipt.pdfPath,
                    onDismiss = { showShareSheet = false }
                )
            }
        } else {
            Box(
                modifier = Modifier.fillMaxSize(),
                contentAlignment = Alignment.Center
            ) {
                CircularProgressIndicator(color = GoldSecondary)
            }
        }
    }
}

private fun formatQty(q: Double): String =
    if (q == q.toLong().toDouble()) "${q.toLong()}" else String.format(java.util.Locale("el", "GR"), "%.3f", q)

private fun openPdfFile(context: Context, file: File) {
    try {
        val uri = FileProvider.getUriForFile(context, "${context.packageName}.fileprovider", file)
        val intent = Intent(Intent.ACTION_VIEW).apply {
            setDataAndType(uri, "application/pdf")
            addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
            addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        }
        context.startActivity(intent)
    } catch (e: Exception) {
        e.printStackTrace()
    }
}
