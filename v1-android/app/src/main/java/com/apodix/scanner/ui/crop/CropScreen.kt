package com.apodix.scanner.ui.crop

import android.graphics.Bitmap
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.gestures.detectDragGestures
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.ui.layout.ContentScale
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import com.apodix.scanner.R
import com.apodix.scanner.theme.GoldSecondary
import com.apodix.scanner.theme.NavyDark
import com.apodix.scanner.theme.NavyPrimary
import org.opencv.core.Point
import kotlin.math.roundToInt

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun CropScreen(
    onNavigateToPreview: () -> Unit,
    onNavigateBack: () -> Unit,
    viewModel: CropViewModel = hiltViewModel()
) {
    val bitmap by viewModel.rawBitmap.collectAsState()
    val corners by viewModel.corners.collectAsState()
    val isProcessing by viewModel.isProcessing.collectAsState()

    var activeHandleIndex by remember { mutableStateOf(-1) }

    LaunchedEffect(key1 = true) {
        viewModel.loadRawImage()
    }

    Scaffold(
        topBar = {
            CenterAlignedTopAppBar(
                title = {
                    Text(
                        text = stringResource(id = R.string.title_crop),
                        fontWeight = FontWeight.Bold,
                        color = Color.White,
                        fontSize = 20.sp
                    )
                },
                navigationIcon = {
                    IconButton(onClick = onNavigateBack) {
                        Icon(
                            imageVector = Icons.Default.ArrowBack,
                            contentDescription = "Πίσω",
                            tint = Color.White
                        )
                    }
                },
                actions = {
                    TextButton(onClick = { viewModel.resetToFull() }) {
                        Icon(
                            imageVector = Icons.Default.CropFree,
                            contentDescription = "Όλη η εικόνα",
                            tint = Color.White,
                            modifier = Modifier.size(20.dp)
                        )
                        Spacer(Modifier.width(4.dp))
                        Text("Όλη", color = Color.White, fontSize = 14.sp, fontWeight = FontWeight.Medium)
                    }
                },
                colors = TopAppBarDefaults.centerAlignedTopAppBarColors(
                    containerColor = NavyPrimary
                )
            )
        }
    ) { paddingValues ->
        Box(
            modifier = Modifier
                .fillMaxSize()
                .background(NavyDark)
                .padding(paddingValues),
            contentAlignment = Alignment.Center
        ) {
            val currentBitmap = bitmap
            if (currentBitmap != null && corners.size == 4) {
                Column(
                    modifier = Modifier.fillMaxSize(),
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.SpaceBetween
                ) {
                    // Instruction Label
                    Box(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(16.dp)
                            .background(Color.Black.copy(alpha = 0.5f), RoundedCornerShape(8.dp))
                            .padding(10.dp),
                        contentAlignment = Alignment.Center
                    ) {
                        Text(
                            text = stringResource(id = R.string.crop_hint),
                            color = Color.White,
                            fontSize = 16.sp,
                            fontWeight = FontWeight.Medium
                        )
                    }

                    // Interactive Cropping Area
                    Box(
                        modifier = Modifier
                            .weight(1f)
                            .fillMaxWidth()
                            .padding(16.dp),
                        contentAlignment = Alignment.Center
                    ) {
                        CropperWidget(
                            bitmap = currentBitmap,
                            corners = corners,
                            activeHandleIndex = activeHandleIndex,
                            onActiveHandleChange = { activeHandleIndex = it },
                            onCornerMoved = { index, x, y ->
                                viewModel.updateCorner(index, x, y)
                            }
                        )
                    }

                    // Magnifier Zoom Glass (shows if user is dragging a handle)
                    if (activeHandleIndex in 0..3) {
                        MagnifierGlass(
                            bitmap = currentBitmap,
                            corner = corners[activeHandleIndex],
                            modifier = Modifier
                                .padding(bottom = 12.dp)
                                .size(90.dp)
                        )
                    }

                    // Action buttons
                    Box(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(24.dp),
                        contentAlignment = Alignment.Center
                    ) {
                        if (isProcessing) {
                            CircularProgressIndicator(color = GoldSecondary)
                        } else {
                            Button(
                                onClick = {
                                    viewModel.confirmCrop(onNavigateToPreview)
                                },
                                colors = ButtonDefaults.buttonColors(containerColor = GoldSecondary),
                                shape = RoundedCornerShape(12.dp),
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .height(56.dp)
                            ) {
                                Row(
                                    verticalAlignment = Alignment.CenterVertically,
                                    horizontalArrangement = Arrangement.Center
                                ) {
                                    Icon(
                                        imageVector = Icons.Filled.Check,
                                        contentDescription = "Επιβεβαίωση",
                                        tint = Color.White,
                                        modifier = Modifier.size(24.dp)
                                    )
                                    Spacer(modifier = Modifier.width(8.dp))
                                    Text(
                                        text = stringResource(id = R.string.action_confirm),
                                        fontSize = 18.sp,
                                        fontWeight = FontWeight.Bold,
                                        color = Color.White
                                    )
                                }
                            }
                        }
                    }
                }
            } else {
                CircularProgressIndicator(color = GoldSecondary)
            }
        }
    }
}

@Composable
fun CropperWidget(
    bitmap: Bitmap,
    corners: List<Point>,
    activeHandleIndex: Int,
    onActiveHandleChange: (Int) -> Unit,
    onCornerMoved: (Int, Double, Double) -> Unit
) {
    BoxWithConstraints(
        modifier = Modifier
            .fillMaxWidth()
            .aspectRatio(bitmap.width.toFloat() / bitmap.height.toFloat()),
        contentAlignment = Alignment.Center
    ) {
        val widthPx = constraints.maxWidth.toFloat()
        val heightPx = constraints.maxHeight.toFloat()
        
        val scaleX = widthPx / bitmap.width
        val scaleY = heightPx / bitmap.height

        val density = LocalDensity.current
        val handleSizeDp = 30.dp
        val handleRadiusPx = with(density) { (handleSizeDp / 2).toPx() }

        // Render rotated/resized bitmap
        Image(
            bitmap = bitmap.asImageBitmap(),
            contentDescription = "Crop raw target",
            modifier = Modifier.fillMaxSize(),
            contentScale = ContentScale.FillBounds
        )

        // Draw selection overlay polygon
        Canvas(modifier = Modifier.fillMaxSize()) {
            val path = Path().apply {
                moveTo((corners[0].x * scaleX).toFloat(), (corners[0].y * scaleY).toFloat())
                lineTo((corners[1].x * scaleX).toFloat(), (corners[1].y * scaleY).toFloat())
                lineTo((corners[2].x * scaleX).toFloat(), (corners[2].y * scaleY).toFloat())
                lineTo((corners[3].x * scaleX).toFloat(), (corners[3].y * scaleY).toFloat())
                close()
            }
            // Draw polygon stroke
            drawPath(
                path = path,
                color = GoldSecondary,
                style = Stroke(width = 3.dp.toPx())
            )
            // Fill translucent
            drawPath(
                path = path,
                color = GoldSecondary.copy(alpha = 0.15f)
            )
        }

        // Draggable corner handles
        corners.forEachIndexed { index, point ->
            val posX = (point.x * scaleX).toFloat()
            val posY = (point.y * scaleY).toFloat()

            Box(
                modifier = Modifier
                    .offset {
                        IntOffset(
                            (posX - handleRadiusPx).roundToInt(),
                            (posY - handleRadiusPx).roundToInt()
                        )
                    }
                    .size(handleSizeDp)
                    .clip(CircleShape)
                    .background(if (index == activeHandleIndex) GoldSecondary else Color.White)
                    .pointerInput(index) {
                        detectDragGestures(
                            onDragStart = {
                                onActiveHandleChange(index)
                            },
                            onDragEnd = {
                                onActiveHandleChange(-1)
                            },
                            onDragCancel = {
                                onActiveHandleChange(-1)
                            },
                            onDrag = { change, dragAmount ->
                                change.consume()
                                val newX = point.x + (dragAmount.x / scaleX)
                                val newY = point.y + (dragAmount.y / scaleY)
                                onCornerMoved(index, newX, newY)
                            }
                        )
                    }
                    .shadow(elevation = 4.dp, shape = CircleShape)
                    .background(Color.White),
                contentAlignment = Alignment.Center
            ) {
                // Inner center point
                Box(
                    modifier = Modifier
                        .size(12.dp)
                        .clip(CircleShape)
                        .background(GoldSecondary)
                )
            }
        }
    }
}

@Composable
fun MagnifierGlass(
    bitmap: Bitmap,
    corner: Point,
    modifier: Modifier = Modifier
) {
    // Tight crop around the corner → strong magnification. Offset is handled so the corner
    // stays exactly under the crosshair even at the image edges.
    val zoomSize = 64
    val data = remember(corner) {
        try {
            val cx = corner.x.toInt()
            val cy = corner.y.toInt()
            val x = (cx - zoomSize / 2).coerceIn(0, (bitmap.width - zoomSize).coerceAtLeast(0))
            val y = (cy - zoomSize / 2).coerceIn(0, (bitmap.height - zoomSize).coerceAtLeast(0))
            val w = zoomSize.coerceAtMost(bitmap.width)
            val h = zoomSize.coerceAtMost(bitmap.height)
            // fraction (0..1) where the actual corner sits inside the crop → crosshair position
            val fx = ((cx - x).toFloat() / w).coerceIn(0f, 1f)
            val fy = ((cy - y).toFloat() / h).coerceIn(0f, 1f)
            Triple(Bitmap.createBitmap(bitmap, x, y, w, h), fx, fy)
        } catch (e: Exception) {
            null
        }
    }

    Card(
        modifier = modifier
            .shadow(elevation = 8.dp, shape = CircleShape)
            .border(3.dp, GoldSecondary, CircleShape),
        shape = CircleShape,
        colors = CardDefaults.cardColors(containerColor = Color.White)
    ) {
        if (data != null) {
            val (cropped, fx, fy) = data
            Box(modifier = Modifier.fillMaxSize()) {
                Image(
                    bitmap = cropped.asImageBitmap(),
                    contentDescription = "Magnified view",
                    modifier = Modifier.fillMaxSize(),
                    contentScale = ContentScale.Crop
                )
                // Precision crosshair at the exact corner location
                Canvas(modifier = Modifier.fillMaxSize()) {
                    val cx = size.width * fx
                    val cy = size.height * fy
                    val len = size.minDimension * 0.5f
                    val col = GoldSecondary
                    drawLine(col, Offset(cx - len, cy), Offset(cx + len, cy), strokeWidth = 2.dp.toPx())
                    drawLine(col, Offset(cx, cy - len), Offset(cx, cy + len), strokeWidth = 2.dp.toPx())
                    drawCircle(col, radius = 5.dp.toPx(), center = Offset(cx, cy), style = Stroke(width = 2.dp.toPx()))
                }
            }
        }
    }
}
