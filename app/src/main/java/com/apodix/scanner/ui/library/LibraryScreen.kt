package com.apodix.scanner.ui.library

import android.text.format.DateUtils
import androidx.compose.animation.*
import androidx.compose.animation.core.*
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.ui.platform.LocalHapticFeedback
import androidx.compose.ui.hapticfeedback.HapticFeedbackType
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
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import coil.compose.rememberAsyncImagePainter
import com.apodix.scanner.R
import com.apodix.scanner.data.db.ReceiptEntity
import com.apodix.scanner.domain.model.ReceiptCategory
import com.apodix.scanner.theme.*
import com.apodix.scanner.ui.components.AppLogoTile
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import java.io.File
import java.text.SimpleDateFormat
import java.util.*

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun LibraryScreen(
    onNavigateToCamera: () -> Unit,
    onNavigateToDetail: (Long) -> Unit,
    viewModel: LibraryViewModel = hiltViewModel()
) {
    val receipts         by viewModel.receipts.collectAsState()
    val searchQuery      by viewModel.searchQuery.collectAsState()
    val selectedCategory by viewModel.selectedCategory.collectAsState()

    val fabPulse = rememberInfiniteTransition(label = "fab")
    val fabScale by fabPulse.animateFloat(
        1f, if (receipts.isEmpty()) 1.13f else 1f,
        infiniteRepeatable(tween(1400, easing = FastOutSlowInEasing), RepeatMode.Reverse),
        label = "fs"
    )

    val listState = rememberLazyListState()
    val haptic = LocalHapticFeedback.current
    // Extended FAB collapses to an icon while scrolling down, expands at the top — keeps the
    // scan action reachable without ever covering the receipt cards.
    val fabExpanded by remember {
        derivedStateOf {
            listState.firstVisibleItemIndex == 0 && listState.firstVisibleItemScrollOffset < 40
        }
    }

    Scaffold(
        topBar = {
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(Brush.horizontalGradient(listOf(NavyPrimary, NavyDark)))
                    .statusBarsPadding()
            ) {
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 20.dp, vertical = 14.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Icon(
                        painter = painterResource(R.drawable.ic_launcher_monochrome),
                        contentDescription = null,
                        tint = Color.White.copy(alpha = 0.95f),
                        modifier = Modifier.size(28.dp)
                    )
                    Spacer(Modifier.width(10.dp))
                    Text(
                        stringResource(R.string.title_library),
                        fontWeight = FontWeight.ExtraBold,
                        fontSize = 22.sp,
                        color = Color.White
                    )
                    Spacer(Modifier.weight(1f))
                    if (receipts.isNotEmpty()) {
                        Surface(
                            shape = RoundedCornerShape(50.dp),
                            color = Color.White.copy(alpha = 0.18f)
                        ) {
                            Text(
                                "${receipts.size}",
                                modifier = Modifier.padding(horizontal = 10.dp, vertical = 3.dp),
                                fontSize = 13.sp,
                                fontWeight = FontWeight.Bold,
                                color = Color.White
                            )
                        }
                    }
                }
            }
        },
        floatingActionButton = {
            ExtendedFloatingActionButton(
                onClick = {
                    haptic.performHapticFeedback(HapticFeedbackType.LongPress)
                    onNavigateToCamera()
                },
                expanded = fabExpanded,
                containerColor = NavyPrimary,
                contentColor = Color.White,
                shape = RoundedCornerShape(18.dp),
                modifier = Modifier
                    .padding(bottom = 8.dp)
                    .shadow(8.dp, RoundedCornerShape(18.dp))
                    .graphicsLayer { scaleX = fabScale; scaleY = fabScale },
                icon = { Icon(Icons.Rounded.CameraAlt, null, modifier = Modifier.size(22.dp)) },
                text = { Text(stringResource(R.string.action_scan), fontWeight = FontWeight.Bold, fontSize = 16.sp) }
            )
        }
    ) { paddingValues ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .background(MaterialTheme.colorScheme.background)
                .padding(paddingValues)
        ) {
            // ── Search bar ────────────────────────────────────────────────────
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 16.dp, vertical = 12.dp)
                    .shadow(2.dp, RoundedCornerShape(50.dp))
                    .clip(RoundedCornerShape(50.dp))
                    .background(MaterialTheme.colorScheme.surface)
                    .padding(horizontal = 16.dp, vertical = 10.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Icon(Icons.Rounded.Search, null, tint = MaterialTheme.colorScheme.onSurfaceVariant, modifier = Modifier.size(20.dp))
                Spacer(Modifier.width(10.dp))
                BasicTextField(
                    value = searchQuery,
                    onValueChange = { viewModel.onSearchQueryChanged(it) },
                    modifier = Modifier.weight(1f),
                    textStyle = LocalTextStyle.current.copy(
                        fontSize = 16.sp,
                        color = MaterialTheme.colorScheme.onSurface
                    ),
                    singleLine = true,
                    decorationBox = @Composable { innerTextField ->
                        Box {
                            if (searchQuery.isEmpty()) {
                                Text(
                                    stringResource(R.string.action_search),
                                    fontSize = 16.sp,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                            }
                            innerTextField()
                        }
                    }
                )
                if (searchQuery.isNotEmpty()) {
                    IconButton(onClick = { viewModel.onSearchQueryChanged("") }, modifier = Modifier.size(20.dp)) {
                        Icon(Icons.Rounded.Close, null, tint = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                }
            }

            // ── Category chips ────────────────────────────────────────────────
            LazyRow(
                contentPadding = PaddingValues(horizontal = 16.dp),
                horizontalArrangement = Arrangement.spacedBy(8.dp),
                modifier = Modifier.padding(bottom = 6.dp)
            ) {
                item {
                    CategoryChip(
                        label = "Όλα",
                        icon = { Icon(Icons.Rounded.GridView, null, modifier = Modifier.size(16.dp)) },
                        selected = selectedCategory == null,
                        onClick = { viewModel.onCategorySelected(null) }
                    )
                }
                items(ReceiptCategory.entries.filter { it != ReceiptCategory.OTHER }) { cat ->
                    CategoryChip(
                        label = cat.displayName,
                        icon = { Icon(cat.icon, null, modifier = Modifier.size(16.dp)) },
                        selected = selectedCategory == cat,
                        onClick = { viewModel.onCategorySelected(cat) },
                        accentColor = cat.color
                    )
                }
            }

            if (receipts.isEmpty()) {
                EmptyStateView()
            } else {
                val grouped = remember(receipts) { groupReceiptsByDate(receipts) }
                LazyColumn(
                    state = listState,
                    contentPadding = PaddingValues(bottom = 112.dp, top = 4.dp),
                    modifier = Modifier.fillMaxSize()
                ) {
                    grouped.forEach { (header, group) ->
                        item(key = "header_$header") {
                            Text(
                                header,
                                style = MaterialTheme.typography.labelLarge.copy(
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                    letterSpacing = 0.8.sp
                                ),
                                modifier = Modifier.padding(start = 20.dp, top = 16.dp, bottom = 6.dp)
                            )
                        }
                        itemsIndexed(group, key = { _, r -> r.id }) { index, receipt ->
                            val offsetY = remember { Animatable(60f) }
                            val alpha   = remember { Animatable(0f) }
                            LaunchedEffect(receipt.id) {
                                delay(index * 45L)
                                launch { offsetY.animateTo(0f, tween(350, easing = FastOutSlowInEasing)) }
                                launch { alpha.animateTo(1f, tween(350)) }
                            }

                            var showDelete by remember { mutableStateOf(false) }
                            if (showDelete) {
                                AlertDialog(
                                    onDismissRequest = { showDelete = false },
                                    title = { Text(stringResource(R.string.delete_confirm_title), fontWeight = FontWeight.Bold, fontSize = 19.sp) },
                                    text  = { Text(stringResource(R.string.delete_confirm_msg), fontSize = 16.sp) },
                                    confirmButton = {
                                        TextButton(onClick = { viewModel.deleteReceipt(receipt); showDelete = false }) {
                                            Text(stringResource(R.string.action_delete), color = ErrorRed, fontWeight = FontWeight.Bold)
                                        }
                                    },
                                    dismissButton = {
                                        TextButton(onClick = { showDelete = false }) {
                                            Text(stringResource(R.string.action_cancel), color = NavyPrimary)
                                        }
                                    }
                                )
                            }

                            Box(
                                modifier = Modifier
                                    .graphicsLayer { translationY = offsetY.value; this.alpha = alpha.value }
                                    .padding(horizontal = 16.dp, vertical = 5.dp)
                            ) {
                                SwipeToDismissContainer(
                                    onDelete = { showDelete = true },
                                    content  = { ReceiptCard(receipt, onClick = { onNavigateToDetail(receipt.id) }) }
                                )
                            }
                        }
                    }
                }
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun SwipeToDismissContainer(onDelete: () -> Unit, content: @Composable () -> Unit) {
    val state = rememberSwipeToDismissBoxState(
        confirmValueChange = {
            if (it == SwipeToDismissBoxValue.EndToStart) { onDelete(); false } else false
        }
    )
    SwipeToDismissBox(
        state = state,
        backgroundContent = {
            val visible = state.dismissDirection == SwipeToDismissBoxValue.EndToStart
            Box(
                Modifier
                    .fillMaxSize()
                    .clip(RoundedCornerShape(20.dp))
                    .background(if (visible) ErrorRed else Color.Transparent)
                    .padding(end = 24.dp),
                contentAlignment = Alignment.CenterEnd
            ) {
                if (visible) {
                    Icon(Icons.Rounded.DeleteOutline, null, tint = Color.White, modifier = Modifier.size(28.dp))
                }
            }
        },
        enableDismissFromStartToEnd = false,
        content = { content() }
    )
}

@Composable
private fun CategoryChip(
    label: String,
    icon: @Composable () -> Unit,
    selected: Boolean,
    onClick: () -> Unit,
    accentColor: Color = NavyPrimary
) {
    val bg   = if (selected) accentColor else MaterialTheme.colorScheme.surfaceVariant
    val text = if (selected) Color.White  else MaterialTheme.colorScheme.onSurfaceVariant

    Row(
        modifier = Modifier
            .clip(RoundedCornerShape(50.dp))
            .background(bg)
            .clickable(onClick = onClick)
            .padding(horizontal = 14.dp, vertical = 7.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(5.dp)
    ) {
        CompositionLocalProvider(LocalContentColor provides text) { icon() }
        Text(label, color = text, fontSize = 13.sp, fontWeight = if (selected) FontWeight.Bold else FontWeight.Medium)
    }
}

@Composable
fun ReceiptCard(receipt: ReceiptEntity, onClick: () -> Unit) {
    val category = remember(receipt.category) { ReceiptCategory.fromId(receipt.category) }
    val time = remember(receipt.createdAt) {
        SimpleDateFormat("HH:mm", Locale.getDefault()).format(Date(receipt.createdAt))
    }
    val amount = remember(receipt.amount) {
        if (receipt.amount > 0) String.format(Locale("el", "GR"), "€ %.2f", receipt.amount) else "—"
    }

    // Tactile press-scale for a responsive, premium feel
    val interaction = remember { MutableInteractionSource() }
    val pressed by interaction.collectIsPressedAsState()
    val pressScale by animateFloatAsState(
        targetValue = if (pressed) 0.97f else 1f,
        animationSpec = spring(dampingRatio = Spring.DampingRatioMediumBouncy, stiffness = Spring.StiffnessMedium),
        label = "press"
    )

    Card(
        onClick = onClick,
        interactionSource = interaction,
        shape = RoundedCornerShape(20.dp),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
        elevation = CardDefaults.cardElevation(2.dp),
        modifier = Modifier
            .fillMaxWidth()
            .graphicsLayer { scaleX = pressScale; scaleY = pressScale }
    ) {
        Row(
            Modifier
                .fillMaxWidth()
                .padding(start = 0.dp, end = 14.dp, top = 0.dp, bottom = 0.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            // Left accent bar
            Box(
                Modifier
                    .width(5.dp)
                    .height(80.dp)
                    .clip(RoundedCornerShape(topStart = 20.dp, bottomStart = 20.dp))
                    .background(category.color)
            )

            Spacer(Modifier.width(12.dp))

            // Thumbnail (falls back to the app-icon tile when no thumbnail exists)
            val thumbFile = File(receipt.thumbnailPath)
            if (thumbFile.exists()) {
                Image(
                    painter = rememberAsyncImagePainter(thumbFile),
                    contentDescription = null,
                    contentScale = ContentScale.Crop,
                    modifier = Modifier
                        .size(64.dp)
                        .clip(RoundedCornerShape(14.dp))
                        .background(MaterialTheme.colorScheme.surfaceVariant)
                )
            } else {
                AppLogoTile(size = 64.dp, cornerPercent = 0.22f)
            }

            Spacer(Modifier.width(12.dp))

            Column(Modifier.weight(1f).padding(vertical = 14.dp)) {
                // Category badge
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(4.dp)
                ) {
                    Icon(
                        category.icon,
                        null,
                        tint = category.color,
                        modifier = Modifier.size(14.dp)
                    )
                    Text(
                        category.displayName,
                        fontSize = 12.sp,
                        fontWeight = FontWeight.Bold,
                        color = category.color
                    )
                }
                Spacer(Modifier.height(4.dp))
                Text(
                    receipt.description,
                    fontSize = 16.sp,
                    fontWeight = FontWeight.SemiBold,
                    color = MaterialTheme.colorScheme.onSurface,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis
                )
                Spacer(Modifier.height(3.dp))
                Text(
                    time,
                    fontSize = 13.sp,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            }

            Text(
                amount,
                fontSize = 18.sp,
                fontWeight = FontWeight.ExtraBold,
                color = NavyPrimary
            )
        }
    }
}

@Composable
private fun EmptyStateView() {
    val inf = rememberInfiniteTransition(label = "float")
    val dy by inf.animateFloat(
        -12f, 12f,
        infiniteRepeatable(tween(2200, easing = EaseInOutSine), RepeatMode.Reverse),
        label = "dy"
    )

    Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
        Column(
            horizontalAlignment = Alignment.CenterHorizontally,
            modifier = Modifier.padding(40.dp)
        ) {
            Box(
                modifier = Modifier
                    .size(120.dp)
                    .offset(y = dy.dp)
                    .clip(CircleShape)
                    .background(NavyPrimary.copy(alpha = 0.08f)),
                contentAlignment = Alignment.Center
            ) {
                AppLogoTile(size = 84.dp)
            }
            Spacer(Modifier.height(28.dp))
            Text(
                stringResource(R.string.empty_receipts),
                fontSize = 20.sp,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
            Spacer(Modifier.height(10.dp))
            Text(
                "Πατήστε το κουμπί ΣΑΡΩΣΗ\nγια να προσθέσετε την πρώτη σας απόδειξη",
                fontSize = 15.sp,
                color = MaterialTheme.colorScheme.onSurfaceVariant.copy(alpha = 0.7f),
                textAlign = androidx.compose.ui.text.style.TextAlign.Center,
                lineHeight = 22.sp
            )
        }
    }
}

private fun groupReceiptsByDate(receipts: List<ReceiptEntity>): Map<String, List<ReceiptEntity>> {
    val yesterday = Calendar.getInstance().apply { add(Calendar.DATE, -1) }
    return receipts.groupBy { r ->
        val cal = Calendar.getInstance().apply { timeInMillis = r.createdAt }
        when {
            DateUtils.isToday(r.createdAt) -> "ΣΗΜΕΡΑ"
            isSameDay(cal, yesterday)       -> "ΧΘΕΣ"
            else -> SimpleDateFormat("EEEE, d MMMM yyyy", Locale("el", "GR"))
                .format(cal.time).uppercase()
        }
    }
}

private fun isSameDay(c1: Calendar, c2: Calendar) =
    c1.get(Calendar.YEAR) == c2.get(Calendar.YEAR) &&
    c1.get(Calendar.DAY_OF_YEAR) == c2.get(Calendar.DAY_OF_YEAR)
