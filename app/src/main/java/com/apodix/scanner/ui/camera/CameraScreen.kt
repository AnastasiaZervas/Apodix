package com.apodix.scanner.ui.camera

import android.Manifest
import android.annotation.SuppressLint
import android.content.Context
import android.content.pm.PackageManager
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Matrix
import android.net.Uri
import android.os.Build
import android.os.VibrationEffect
import android.os.Vibrator
import android.os.VibratorManager
import android.util.Log
import android.util.Size
import android.view.MotionEvent
import android.view.Surface
import java.util.concurrent.TimeUnit
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.camera.core.*
import androidx.camera.lifecycle.ProcessCameraProvider
import androidx.camera.view.PreviewView
import androidx.compose.animation.core.*
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.scale
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalLifecycleOwner
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.core.content.ContextCompat
import androidx.hilt.navigation.compose.hiltViewModel
import com.apodix.scanner.R
import com.apodix.scanner.scanner.DocumentDetector
import com.apodix.scanner.theme.GoldSecondary
import com.apodix.scanner.theme.NavyDark
import com.apodix.scanner.theme.NavyPrimary
import java.io.File
import java.io.FileOutputStream
import java.util.concurrent.ExecutorService
import java.util.concurrent.Executors

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun CameraScreen(
    onNavigateToPreview: () -> Unit,
    onNavigateToManualCrop: () -> Unit,
    onNavigateBack: () -> Unit,
    viewModel: CameraViewModel = hiltViewModel()
) {
    val context = LocalContext.current
    val lifecycleOwner = LocalLifecycleOwner.current
    val uiState by viewModel.uiState.collectAsState()

    // Camera State
    var hasCameraPermission by remember {
        mutableStateOf(
            ContextCompat.checkSelfPermission(context, Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED
        )
    }

    val permissionLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.RequestPermission()
    ) { isGranted ->
        hasCameraPermission = isGranted
    }

    LaunchedEffect(key1 = true) {
        if (!hasCameraPermission) {
            permissionLauncher.launch(Manifest.permission.CAMERA)
        }
        viewModel.setIdle()
    }

    // Camera controller references
    val cameraProviderFuture = remember { ProcessCameraProvider.getInstance(context) }
    var imageCapture by remember { mutableStateOf<ImageCapture?>(null) }
    var camera by remember { mutableStateOf<Camera?>(null) }
    var flashEnabled by remember { mutableStateOf(false) }
    // Tap-to-focus ring position (in preview px); cleared after a short delay
    var focusRing by remember { mutableStateOf<androidx.compose.ui.geometry.Offset?>(null) }

    // Dynamic Edge Detection Points
    var detectedPoints by remember { mutableStateOf<List<org.opencv.core.Point>?>(null) }
    // Grid sizes to map coordinates
    var previewWidth by remember { mutableStateOf(1) }
    var previewHeight by remember { mutableStateOf(1) }

    // Image analyzer executor
    val cameraExecutor: ExecutorService = remember { Executors.newSingleThreadExecutor() }

    // Gallery Picker launcher
    val galleryLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.GetContent()
    ) { uri: Uri? ->
        if (uri != null) {
            // Copy gallery image to raw_capture.jpg cache, then auto-process
            copyUriToCache(context, uri, "raw_capture.jpg")
            viewModel.processCaptured(
                onAuto = { onNavigateToPreview() },
                onManual = { onNavigateToManualCrop() }
            )
        }
    }

    // Edge pulse animation
    val infiniteTransition = rememberInfiniteTransition(label = "edgePulse")
    val pulseAlpha by infiniteTransition.animateFloat(
        initialValue = 0.4f,
        targetValue = 0.8f,
        animationSpec = infiniteRepeatable(
            animation = tween(durationMillis = 800, easing = LinearEasing),
            repeatMode = RepeatMode.Reverse
        ),
        label = "pulseAlpha"
    )

    // Laser scan line sweep
    val scanLineOffset by infiniteTransition.animateFloat(
        initialValue = 0f,
        targetValue = 1f,
        animationSpec = infiniteRepeatable(
            animation = tween(durationMillis = 2000, easing = FastOutSlowInEasing),
            repeatMode = RepeatMode.Reverse
        ),
        label = "scanOffset"
    )

    // Handle photo capture click
    val onCaptureClick = {
        val capture = imageCapture
        if (capture != null && uiState == CameraUiState.Idle) {
            viewModel.setCapturing()
            triggerHapticFeedback(context)

            val photoFile = File(context.cacheDir, "raw_capture.jpg")
            val outputOptions = ImageCapture.OutputFileOptions.Builder(photoFile).build()

            capture.takePicture(
                outputOptions,
                ContextCompat.getMainExecutor(context),
                object : ImageCapture.OnImageSavedCallback {
                    override fun onImageSaved(outputFileResults: ImageCapture.OutputFileResults) {
                        // Ensure correct rotation, then run the automatic scan pipeline
                        fixImageRotation(photoFile)
                        viewModel.processCaptured(
                            onAuto = { onNavigateToPreview() },
                            onManual = { onNavigateToManualCrop() }
                        )
                    }

                    override fun onError(exception: ImageCaptureException) {
                        viewModel.setError(exception.message ?: "Σφάλμα λήψης")
                    }
                }
            )
        }
    }

    Scaffold(
        topBar = {
            CenterAlignedTopAppBar(
                title = {
                    Text(
                        text = "Λήψη Απόδειξης",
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
                    // Flash toggle
                    IconButton(onClick = {
                        flashEnabled = !flashEnabled
                        camera?.cameraControl?.enableTorch(flashEnabled)
                    }) {
                        Icon(
                            imageVector = if (flashEnabled) Icons.Filled.FlashOn else Icons.Filled.FlashOff,
                            contentDescription = "Φλας",
                            tint = if (flashEnabled) GoldSecondary else Color.White
                        )
                    }
                },
                colors = TopAppBarDefaults.centerAlignedTopAppBarColors(
                    containerColor = NavyPrimary
                )
            )
        }
    ) { paddingValues ->
        if (hasCameraPermission) {
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .background(Color.Black)
                    .padding(paddingValues)
            ) {
                // Camera Preview layout
                AndroidView(
                    modifier = Modifier.fillMaxSize(),
                    factory = { ctx ->
                        val previewView = PreviewView(ctx).apply {
                            scaleType = PreviewView.ScaleType.FILL_CENTER
                        }

                        cameraProviderFuture.addListener({
                            val cameraProvider = cameraProviderFuture.get()
                            
                            val preview = Preview.Builder().build().also {
                                it.setSurfaceProvider(previewView.surfaceProvider)
                            }

                            imageCapture = ImageCapture.Builder()
                                .setCaptureMode(ImageCapture.CAPTURE_MODE_MAXIMIZE_QUALITY)
                                .build()

                            // Image analysis for real-time edge detection
                            val imageAnalysis = ImageAnalysis.Builder()
                                .setTargetResolution(Size(480, 640))
                                .setBackpressureStrategy(ImageAnalysis.STRATEGY_KEEP_ONLY_LATEST)
                                .build()

                            imageAnalysis.setAnalyzer(cameraExecutor, ImageAnalysis.Analyzer { imageProxy ->
                                @SuppressLint("UnsafeOptInUsageError")
                                val mediaImage = imageProxy.image
                                if (mediaImage != null) {
                                    val rotationDegrees = imageProxy.imageInfo.rotationDegrees
                                    val bitmap = imageProxy.toBitmap()
                                    if (bitmap != null) {
                                        // Rotate bitmap matching viewfinder
                                        val rotated = rotateBitmap(bitmap, rotationDegrees.toFloat())
                                        
                                        // Detect corners
                                        val points = DocumentDetector.detectDocument(rotated)
                                        
                                        // Map coordinates matching screen bounds
                                        if (points != null) {
                                            detectedPoints = points
                                            previewWidth = rotated.width
                                            previewHeight = rotated.height
                                        } else {
                                            detectedPoints = null
                                        }
                                        
                                        rotated.recycle()
                                    }
                                }
                                imageProxy.close()
                            })

                            try {
                                cameraProvider.unbindAll()
                                camera = cameraProvider.bindToLifecycle(
                                    lifecycleOwner,
                                    CameraSelector.DEFAULT_BACK_CAMERA,
                                    preview,
                                    imageCapture,
                                    imageAnalysis
                                )
                            } catch (e: Exception) {
                                Log.e("CameraScreen", "Camera binding failed", e)
                            }
                        }, ContextCompat.getMainExecutor(ctx))

                        previewView
                    }
                )

                // Overlay drawing Canvas (Blue Edge & Scanner line)
                val points = detectedPoints
                Canvas(modifier = Modifier.fillMaxSize()) {
                    val scaleX = size.width / previewWidth
                    val scaleY = size.height / previewHeight

                    // 1. Draw Edge Detection Overlay
                    if (points != null && points.size == 4) {
                        val path = Path().apply {
                            moveTo((points[0].x * scaleX).toFloat(), (points[0].y * scaleY).toFloat())
                            lineTo((points[1].x * scaleX).toFloat(), (points[1].y * scaleY).toFloat())
                            lineTo((points[2].x * scaleX).toFloat(), (points[2].y * scaleY).toFloat())
                            lineTo((points[3].x * scaleX).toFloat(), (points[3].y * scaleY).toFloat())
                            close()
                        }
                        drawPath(
                            path = path,
                            color = Color(0xFF0288D1).copy(alpha = pulseAlpha),
                            style = Stroke(width = 4.dp.toPx())
                        )
                    }

                    // 2. Draw horizontal Laser line sweep
                    drawRect(
                        color = GoldSecondary.copy(alpha = 0.6f),
                        topLeft = androidx.compose.ui.geometry.Offset(0f, size.height * scanLineOffset),
                        size = androidx.compose.ui.geometry.Size(size.width, 4.dp.toPx())
                    )
                }

                // Top Hint Text Overlay
                Box(
                    modifier = Modifier
                        .fillMaxWidth()
                        .align(Alignment.TopCenter)
                        .padding(16.dp)
                        .background(Color.Black.copy(alpha = 0.6f), RoundedCornerShape(8.dp))
                        .padding(12.dp)
                ) {
                    Text(
                        text = stringResource(id = R.string.camera_hint),
                        color = Color.White,
                        fontSize = 16.sp,
                        fontWeight = FontWeight.Medium,
                        modifier = Modifier.align(Alignment.Center)
                    )
                }

                // Bottom Controls Row (Gallery Pick, Shutter Button, Back Button)
                Box(
                    modifier = Modifier
                        .fillMaxWidth()
                        .align(Alignment.BottomCenter)
                        .background(Color.Black.copy(alpha = 0.5f))
                        .padding(horizontal = 24.dp, vertical = 24.dp)
                ) {
                    // Gallery Button (Left)
                    Box(
                        modifier = Modifier
                            .align(Alignment.CenterStart)
                            .size(56.dp)
                            .clip(CircleShape)
                            .background(Color.White.copy(alpha = 0.2f))
                            .clickable { galleryLauncher.launch("image/*") },
                        contentAlignment = Alignment.Center
                    ) {
                        Icon(
                            imageVector = Icons.Filled.PhotoLibrary,
                            contentDescription = "Γκαλερί",
                            tint = Color.White,
                            modifier = Modifier.size(28.dp)
                        )
                    }

                    // Shutter Button (Center)
                    Box(
                        modifier = Modifier
                            .align(Alignment.Center)
                            .size(76.dp)
                            .clip(CircleShape)
                            .background(Color.White)
                            .clickable { onCaptureClick() }
                            .padding(6.dp)
                            .clip(CircleShape)
                            .background(if (uiState == CameraUiState.Capturing) Color.LightGray else GoldSecondary)
                    )

                    // Help/Flash hint (Right)
                    Box(
                        modifier = Modifier
                            .align(Alignment.CenterEnd)
                            .size(56.dp)
                            .clip(CircleShape)
                            .background(Color.White.copy(alpha = 0.2f))
                            .clickable { onNavigateBack() },
                        contentAlignment = Alignment.Center
                    ) {
                        Icon(
                            imageVector = Icons.Default.ArrowBack,
                            contentDescription = "Πίσω",
                            tint = Color.White,
                            modifier = Modifier.size(28.dp)
                        )
                    }
                }

                // Processing overlay (auto-scan: detect → deskew → enhance)
                if (uiState == CameraUiState.Capturing || uiState == CameraUiState.Processing) {
                    Box(
                        modifier = Modifier
                            .fillMaxSize()
                            .background(Color.Black.copy(alpha = 0.7f)),
                        contentAlignment = Alignment.Center
                    ) {
                        Column(horizontalAlignment = Alignment.CenterHorizontally) {
                            CircularProgressIndicator(color = GoldSecondary, strokeWidth = 3.dp)
                            Spacer(modifier = Modifier.height(20.dp))
                            Text(
                                text = if (uiState == CameraUiState.Processing)
                                    "Αυτόματο ίσιωμα & καθαρισμός..." else "Λήψη...",
                                color = Color.White,
                                fontSize = 16.sp,
                                fontWeight = FontWeight.Medium
                            )
                        }
                    }
                }
            }
        } else {
            // No Permission View
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .background(NavyDark)
                    .padding(24.dp),
                contentAlignment = Alignment.Center
            ) {
                Text(
                    text = "Απαιτείται άδεια κάμερας για τη λήψη αποδείξεων.",
                    color = Color.White,
                    fontSize = 18.sp,
                    fontWeight = FontWeight.Medium
                )
            }
        }
    }
}

// Helper: Copies chosen image from Uri to Cache Directory
private fun copyUriToCache(context: Context, uri: Uri, cacheName: String) {
    try {
        context.contentResolver.openInputStream(uri).use { inputStream ->
            val cacheFile = File(context.cacheDir, cacheName)
            FileOutputStream(cacheFile).use { outputStream ->
                inputStream?.copyTo(outputStream)
            }
        }
    } catch (e: Exception) {
        e.printStackTrace()
    }
}

// Helper: Rotate Bitmap
private fun rotateBitmap(bitmap: Bitmap, degrees: Float): Bitmap {
    if (degrees == 0f) return bitmap
    val matrix = Matrix().apply { postRotate(degrees) }
    return Bitmap.createBitmap(bitmap, 0, 0, bitmap.width, bitmap.height, matrix, true)
}

// Helper: Trigger vibration haptic feedback
private fun triggerHapticFeedback(context: Context) {
    try {
        val vibrator = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
            val manager = context.getSystemService(Context.VIBRATOR_MANAGER_SERVICE) as VibratorManager
            manager.defaultVibrator
        } else {
            @Suppress("DEPRECATION")
            context.getSystemService(Context.VIBRATOR_SERVICE) as Vibrator
        }

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            vibrator.vibrate(VibrationEffect.createOneShot(50, VibrationEffect.DEFAULT_AMPLITUDE))
        } else {
            @Suppress("DEPRECATION")
            vibrator.vibrate(50)
        }
    } catch (e: Exception) {
        e.printStackTrace()
    }
}

// Helper: Ensure the captured image orientation is fixed/flattened.
// CameraX may save raw captured file in landscape or with EXIF tag rotation.
// We load it, check orientation, apply rotation if needed, and save it back.
private fun fixImageRotation(file: File) {
    try {
        val options = BitmapFactory.Options().apply { inJustDecodeBounds = true }
        BitmapFactory.decodeFile(file.absolutePath, options)
        
        val bitmap = BitmapFactory.decodeFile(file.absolutePath)
        // Check image height vs width. Viewfinder is vertical.
        // If width > height, we rotate 90 degrees to make it vertical.
        if (bitmap.width > bitmap.height) {
            val rotated = rotateBitmap(bitmap, 90f)
            FileOutputStream(file).use { out ->
                rotated.compress(Bitmap.CompressFormat.JPEG, 95, out)
            }
            rotated.recycle()
        }
        bitmap.recycle()
    } catch (e: Exception) {
        e.printStackTrace()
    }
}
