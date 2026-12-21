package com.apodix.scanner.ui.crop

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.apodix.scanner.scanner.DocumentDetector
import com.apodix.scanner.scanner.PerspectiveCorrector
import dagger.hilt.android.lifecycle.HiltViewModel
import dagger.hilt.android.qualifiers.ApplicationContext
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.opencv.core.Point
import java.io.File
import java.io.FileOutputStream
import javax.inject.Inject

@HiltViewModel
class CropViewModel @Inject constructor(
    @ApplicationContext private val context: Context
) : ViewModel() {

    private val _rawBitmap = MutableStateFlow<Bitmap?>(null)
    val rawBitmap: StateFlow<Bitmap?> = _rawBitmap

    private val _corners = MutableStateFlow<List<Point>>(emptyList())
    val corners: StateFlow<List<Point>> = _corners

    private val _isProcessing = MutableStateFlow(false)
    val isProcessing: StateFlow<Boolean> = _isProcessing

    fun loadRawImage() {
        viewModelScope.launch(Dispatchers.IO) {
            val file = File(context.cacheDir, "raw_capture.jpg")
            if (file.exists()) {
                val bitmap = BitmapFactory.decodeFile(file.absolutePath)
                if (bitmap != null) {
                    _rawBitmap.value = bitmap
                    
                    // Run OpenCV document detection to initialize corners
                    val detected = DocumentDetector.detectDocument(bitmap)
                    if (detected != null && detected.size == 4) {
                        _corners.value = detected
                    } else {
                        // If no document detected, default to a centered rectangle (margin of 10%)
                        val w = bitmap.width.toDouble()
                        val h = bitmap.height.toDouble()
                        _corners.value = listOf(
                            Point(w * 0.1, h * 0.1),  // Top-Left
                            Point(w * 0.9, h * 0.1),  // Top-Right
                            Point(w * 0.9, h * 0.9),  // Bottom-Right
                            Point(w * 0.1, h * 0.9)   // Bottom-Left
                        )
                    }
                }
            }
        }
    }

    /** Resets the selection to the full image (useful when auto-detection is off). */
    fun resetToFull() {
        val bitmap = _rawBitmap.value ?: return
        val w = bitmap.width.toDouble()
        val h = bitmap.height.toDouble()
        _corners.value = listOf(
            Point(0.0, 0.0), Point(w, 0.0), Point(w, h), Point(0.0, h)
        )
    }

    fun updateCorner(index: Int, newX: Double, newY: Double) {
        val current = _corners.value.toMutableList()
        if (index in current.indices) {
            val bitmap = _rawBitmap.value ?: return
            
            // Constrain points inside bitmap boundaries
            val boundedX = newX.coerceIn(0.0, bitmap.width.toDouble())
            val boundedY = newY.coerceIn(0.0, bitmap.height.toDouble())
            
            current[index] = Point(boundedX, boundedY)
            _corners.value = current
        }
    }

    fun confirmCrop(onSuccess: () -> Unit) {
        val bitmap = _rawBitmap.value ?: return
        val currentCorners = _corners.value
        if (currentCorners.size != 4) return

        _isProcessing.value = true
        viewModelScope.launch(Dispatchers.IO) {
            try {
                // Apply OpenCV Perspective Warp, then produce the clean black-and-white
                // "scanned document" (paper isolated, background whitened, Sauvola text).
                val warped = PerspectiveCorrector.warpDocument(bitmap, currentCorners)
                val enhanced = com.apodix.scanner.scanner.DocumentScanner.cleanScan(warped)

                val croppedFile = File(context.cacheDir, "cropped_capture.jpg")
                FileOutputStream(croppedFile).use { out ->
                    enhanced.compress(Bitmap.CompressFormat.JPEG, 95, out)
                }

                warped.recycle()
                enhanced.recycle()

                withContext(Dispatchers.Main) {
                    _isProcessing.value = false
                    onSuccess()
                }
            } catch (e: Exception) {
                e.printStackTrace()
                withContext(Dispatchers.Main) {
                    _isProcessing.value = false
                }
            }
        }
    }

    override fun onCleared() {
        super.onCleared()
        _rawBitmap.value?.recycle()
    }
}
