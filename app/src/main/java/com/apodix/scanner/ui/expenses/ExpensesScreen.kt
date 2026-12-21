package com.apodix.scanner.ui.expenses

import androidx.compose.animation.core.*
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import com.apodix.scanner.R
import com.apodix.scanner.ocr.ReceiptParser
import com.apodix.scanner.domain.model.ReceiptCategory
import com.apodix.scanner.theme.*
import com.apodix.scanner.ui.components.AnimatedCountUp
import com.apodix.scanner.ui.components.PieChart
import com.apodix.scanner.ui.components.PieChartSlice
import java.text.SimpleDateFormat
import java.util.*

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ExpensesScreen(viewModel: ExpensesViewModel = hiltViewModel()) {
    val selectedMonth  by viewModel.selectedMonth.collectAsState()
    val receipts       by viewModel.monthlyReceipts.collectAsState()
    val totalExpenses  by viewModel.totalExpenses.collectAsState()
    val slices         by viewModel.pieChartSlices.collectAsState()
    val comparison     by viewModel.comparisonStatus.collectAsState()
    val topProducts    by viewModel.topProducts.collectAsState()

    val monthName = remember(selectedMonth) {
        SimpleDateFormat("MMMM yyyy", Locale("el", "GR"))
            .format(selectedMonth.time).replaceFirstChar { it.uppercase() }
    }

    Scaffold(
        topBar = {
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(Brush.horizontalGradient(listOf(NavyPrimary, NavyDark)))
                    .statusBarsPadding()
                    .padding(horizontal = 20.dp, vertical = 14.dp)
            ) {
                Text(
                    stringResource(R.string.title_expenses),
                    fontWeight = FontWeight.ExtraBold,
                    fontSize = 22.sp,
                    color = Color.White,
                    modifier = Modifier.align(Alignment.CenterStart)
                )
            }
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .background(MaterialTheme.colorScheme.background)
                .padding(padding)
                .verticalScroll(rememberScrollState())
        ) {
            Spacer(Modifier.height(16.dp))

            // ── Month selector ─────────────────────────────────────────────────
            Card(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 16.dp),
                shape = RoundedCornerShape(18.dp),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
                elevation = CardDefaults.cardElevation(2.dp)
            ) {
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 8.dp, vertical = 4.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.SpaceBetween
                ) {
                    IconButton(onClick = { viewModel.navigateToPreviousMonth() }) {
                        Icon(Icons.Rounded.ChevronLeft, null, tint = NavyPrimary, modifier = Modifier.size(32.dp))
                    }
                    Text(
                        monthName,
                        fontWeight = FontWeight.Bold,
                        fontSize = 18.sp,
                        color = MaterialTheme.colorScheme.onSurface
                    )
                    IconButton(onClick = { viewModel.navigateToNextMonth() }) {
                        Icon(Icons.Rounded.ChevronRight, null, tint = NavyPrimary, modifier = Modifier.size(32.dp))
                    }
                }
            }

            Spacer(Modifier.height(12.dp))

            // ── Total amount card ──────────────────────────────────────────────
            Card(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 16.dp),
                shape = RoundedCornerShape(22.dp),
                colors = CardDefaults.cardColors(containerColor = Color.Transparent),
                elevation = CardDefaults.cardElevation(0.dp)
            ) {
                Box(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(
                            Brush.linearGradient(listOf(NavyPrimary, Color(0xFF0D47A1)))
                        )
                        .padding(28.dp),
                    contentAlignment = Alignment.Center
                ) {
                    Column(horizontalAlignment = Alignment.CenterHorizontally) {
                        Text(
                            stringResource(R.string.total_expenses_month),
                            color = Color.White.copy(alpha = 0.75f),
                            fontSize = 14.sp,
                            fontWeight = FontWeight.Medium,
                            letterSpacing = 0.8.sp
                        )
                        Spacer(Modifier.height(8.dp))
                        AnimatedCountUp(
                            targetValue = totalExpenses,
                            style = MaterialTheme.typography.displaySmall.copy(
                                color = Color.White,
                                fontWeight = FontWeight.ExtraBold
                            )
                        )
                        Spacer(Modifier.height(6.dp))
                        Text(
                            "${receipts.size} αποδείξεις",
                            color = Color.White.copy(alpha = 0.55f),
                            fontSize = 13.sp
                        )
                    }
                }
            }

            if (receipts.isEmpty()) {
                // ── Empty state ────────────────────────────────────────────────
                Card(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(16.dp),
                    shape = RoundedCornerShape(18.dp),
                    colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
                    elevation = CardDefaults.cardElevation(1.dp)
                ) {
                    Box(
                        Modifier
                            .fillMaxWidth()
                            .padding(48.dp),
                        contentAlignment = Alignment.Center
                    ) {
                        Text(
                            "Δεν υπάρχουν έξοδα για αυτόν τον μήνα",
                            fontSize = 17.sp,
                            fontWeight = FontWeight.Medium,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                            textAlign = TextAlign.Center
                        )
                    }
                }
            } else {
                Spacer(Modifier.height(16.dp))

                // ── Pie chart ──────────────────────────────────────────────────
                Card(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 16.dp),
                    shape = RoundedCornerShape(20.dp),
                    colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
                    elevation = CardDefaults.cardElevation(2.dp)
                ) {
                    Column(Modifier.padding(20.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                        Text(
                            "Κατανομή Εξόδων",
                            fontWeight = FontWeight.Bold,
                            fontSize = 16.sp,
                            color = MaterialTheme.colorScheme.onSurface
                        )
                        Spacer(Modifier.height(16.dp))
                        PieChart(slices = slices, modifier = Modifier.size(220.dp)) {
                            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                                Text(
                                    "Σύνολο",
                                    fontSize = 12.sp,
                                    fontWeight = FontWeight.Medium,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                    letterSpacing = 0.5.sp
                                )
                                Text(
                                    String.format(Locale("el", "GR"), "€%,.0f", totalExpenses),
                                    fontSize = 26.sp,
                                    fontWeight = FontWeight.ExtraBold,
                                    color = MaterialTheme.colorScheme.onSurface
                                )
                                Text(
                                    if (slices.size == 1) "1 κατηγορία" else "${slices.size} κατηγορίες",
                                    fontSize = 11.sp,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                            }
                        }
                    }
                }

                // ── Comparison card ────────────────────────────────────────────
                ComparisonCard(comparison)

                Spacer(Modifier.height(12.dp))

                // ── Category breakdown ─────────────────────────────────────────
                Card(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 16.dp),
                    shape = RoundedCornerShape(20.dp),
                    colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
                    elevation = CardDefaults.cardElevation(2.dp)
                ) {
                    Column(Modifier.padding(20.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
                        Text("Ανά Κατηγορία", fontWeight = FontWeight.Bold, fontSize = 16.sp)
                        slices.forEach { slice ->
                            CategoryProgressRow(
                                slice = slice,
                                total = totalExpenses,
                                count = receipts.count { it.category == slice.category.id }
                            )
                        }
                    }
                }

                // ── Top products ───────────────────────────────────────────────
                if (topProducts.isNotEmpty()) {
                    Spacer(Modifier.height(12.dp))
                    Card(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(horizontal = 16.dp),
                        shape = RoundedCornerShape(20.dp),
                        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
                        elevation = CardDefaults.cardElevation(2.dp)
                    ) {
                        Column(Modifier.padding(20.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Icon(Icons.Rounded.Star, null, tint = WarningAmber, modifier = Modifier.size(20.dp))
                                Spacer(Modifier.width(8.dp))
                                Text("Πιο Συχνά Προϊόντα", fontWeight = FontWeight.Bold, fontSize = 16.sp)
                            }
                            topProducts.forEachIndexed { i, product ->
                                Row(
                                    Modifier.fillMaxWidth(),
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Box(
                                        Modifier
                                            .size(28.dp)
                                            .clip(RoundedCornerShape(50.dp))
                                            .background(NavyPrimary.copy(alpha = 0.10f)),
                                        contentAlignment = Alignment.Center
                                    ) {
                                        Text("${i + 1}", fontSize = 12.sp, fontWeight = FontWeight.Bold, color = NavyPrimary)
                                    }
                                    Spacer(Modifier.width(10.dp))
                                    Text(
                                        product.name,
                                        modifier = Modifier.weight(1f),
                                        fontSize = 15.sp,
                                        maxLines = 1,
                                        overflow = TextOverflow.Ellipsis
                                    )
                                    Text(
                                        String.format(Locale("el", "GR"), "€ %.2f", product.totalSpent),
                                        fontSize = 15.sp,
                                        fontWeight = FontWeight.Bold,
                                        color = NavyPrimary
                                    )
                                }
                            }
                        }
                    }
                }

                // ── Receipt list with product breakdown ────────────────────────
                Spacer(Modifier.height(12.dp))
                SectionHeader("Οι Αποδείξεις του Μήνα")

                receipts.forEach { receipt ->
                    val items = remember(receipt.itemsJson) {
                        ReceiptParser.deserializeItems(receipt.itemsJson)
                    }
                    val cat = remember(receipt.category) { ReceiptCategory.fromId(receipt.category) }
                    val dateStr = remember(receipt.createdAt) {
                        SimpleDateFormat("d MMM, HH:mm", Locale("el", "GR")).format(Date(receipt.createdAt))
                    }
                    var expanded by remember { mutableStateOf(false) }

                    Card(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(horizontal = 16.dp, vertical = 4.dp),
                        shape = RoundedCornerShape(16.dp),
                        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
                        elevation = CardDefaults.cardElevation(1.dp)
                    ) {
                        Column(Modifier.padding(14.dp)) {
                            Row(
                                Modifier.fillMaxWidth(),
                                verticalAlignment = Alignment.CenterVertically
                            ) {
                                Box(
                                    Modifier
                                        .size(36.dp)
                                        .clip(RoundedCornerShape(10.dp))
                                        .background(cat.color.copy(alpha = 0.13f)),
                                    contentAlignment = Alignment.Center
                                ) {
                                    Icon(cat.icon, null, tint = cat.color, modifier = Modifier.size(20.dp))
                                }
                                Spacer(Modifier.width(10.dp))
                                Column(Modifier.weight(1f)) {
                                    Text(receipt.description, fontSize = 15.sp, fontWeight = FontWeight.SemiBold, maxLines = 1, overflow = TextOverflow.Ellipsis)
                                    Text(dateStr, fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                }
                                Text(
                                    String.format(Locale("el", "GR"), "€ %.2f", receipt.amount),
                                    fontSize = 16.sp,
                                    fontWeight = FontWeight.ExtraBold,
                                    color = NavyPrimary
                                )
                                if (items.isNotEmpty()) {
                                    Spacer(Modifier.width(4.dp))
                                    IconButton(onClick = { expanded = !expanded }, modifier = Modifier.size(24.dp)) {
                                        Icon(
                                            if (expanded) Icons.Rounded.ExpandLess else Icons.Rounded.ExpandMore,
                                            null,
                                            tint = MaterialTheme.colorScheme.onSurfaceVariant,
                                            modifier = Modifier.size(18.dp)
                                        )
                                    }
                                }
                            }
                            if (expanded && items.isNotEmpty()) {
                                Spacer(Modifier.height(10.dp))
                                HorizontalDivider(color = MaterialTheme.colorScheme.outlineVariant)
                                Spacer(Modifier.height(8.dp))
                                items.forEach { item ->
                                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                                        Text(item.name, fontSize = 13.sp, color = MaterialTheme.colorScheme.onSurfaceVariant, modifier = Modifier.weight(1f))
                                        Text(
                                            String.format(Locale("el", "GR"), "€ %.2f", item.price),
                                            fontSize = 13.sp,
                                            fontWeight = FontWeight.SemiBold
                                        )
                                    }
                                }
                            }
                        }
                    }
                }
            }

            Spacer(Modifier.height(100.dp))
        }
    }
}

@Composable
private fun SectionHeader(title: String) {
    Text(
        title,
        style = MaterialTheme.typography.labelLarge.copy(
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            letterSpacing = 0.8.sp
        ),
        modifier = Modifier.padding(start = 20.dp, bottom = 6.dp)
    )
}

@Composable
fun ComparisonCard(comparison: MonthlyComparison) {
    val text = when (comparison) {
        is MonthlyComparison.Saved    -> "Εξοικονομήσατε €${String.format(Locale("el","GR"), "%.2f", comparison.diffAmount)} σε σχέση με τον προηγούμενο μήνα 🎉"
        is MonthlyComparison.Exceeded -> "Ξοδέψατε €${String.format(Locale("el","GR"), "%.2f", comparison.diffAmount)} περισσότερα από τον προηγούμενο μήνα"
        MonthlyComparison.Equal       -> "Ίδιες δαπάνες με τον προηγούμενο μήνα"
        MonthlyComparison.NoData      -> ""
    }
    if (text.isEmpty()) return

    val bg = when (comparison) {
        is MonthlyComparison.Saved    -> SuccessGreen.copy(alpha = 0.10f)
        is MonthlyComparison.Exceeded -> ErrorRed.copy(alpha = 0.10f)
        else -> MaterialTheme.colorScheme.surfaceVariant
    }
    val textColor = when (comparison) {
        is MonthlyComparison.Saved    -> SuccessGreen
        is MonthlyComparison.Exceeded -> ErrorRed
        else -> MaterialTheme.colorScheme.onSurface
    }
    val icon = when (comparison) {
        is MonthlyComparison.Saved    -> Icons.Rounded.TrendingDown
        is MonthlyComparison.Exceeded -> Icons.Rounded.TrendingUp
        else -> Icons.Rounded.HorizontalRule
    }

    Card(
        modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 6.dp),
        shape = RoundedCornerShape(14.dp),
        colors = CardDefaults.cardColors(containerColor = bg),
        elevation = CardDefaults.cardElevation(0.dp)
    ) {
        Row(
            Modifier.padding(16.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Icon(icon, null, tint = textColor, modifier = Modifier.size(22.dp))
            Spacer(Modifier.width(10.dp))
            Text(text, color = textColor, fontWeight = FontWeight.SemiBold, fontSize = 14.sp, lineHeight = 20.sp)
        }
    }
}

@Composable
fun CategoryProgressRow(slice: PieChartSlice, total: Double, count: Int) {
    val pct = if (total > 0.0) (slice.amount / total).toFloat() else 0f
    val animPct by animateFloatAsState(pct, tween(900), label = "pct")

    Column(Modifier.fillMaxWidth()) {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Box(
                    Modifier.size(36.dp).clip(RoundedCornerShape(9.dp)).background(slice.category.color.copy(alpha = 0.13f)),
                    contentAlignment = Alignment.Center
                ) {
                    Icon(slice.category.icon, null, tint = slice.category.color, modifier = Modifier.size(20.dp))
                }
                Spacer(Modifier.width(10.dp))
                Column {
                    Text(slice.category.displayName, fontSize = 15.sp, fontWeight = FontWeight.SemiBold)
                    Text(if (count == 1) "1 απόδειξη" else "$count αποδείξεις", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
            }
            Column(horizontalAlignment = Alignment.End) {
                Text(String.format(Locale("el", "GR"), "€ %.2f", slice.amount), fontSize = 15.sp, fontWeight = FontWeight.Bold)
                Text("${(pct * 100).toInt()}%", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
        Spacer(Modifier.height(6.dp))
        LinearProgressIndicator(
            progress = { animPct },
            modifier = Modifier.fillMaxWidth().height(6.dp).clip(RoundedCornerShape(3.dp)),
            color = slice.category.color,
            trackColor = MaterialTheme.colorScheme.surfaceVariant
        )
    }
}
