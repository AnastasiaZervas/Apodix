package com.apodix.scanner.ui.camera

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.apodix.scanner.scanner.DocumentDetector
import com.apodix.scanner.scanner.DocumentScanner
import com.apodix.scanner.scanner.PerspectiveCorrector
import dagger.hilt.android.lifecycle.HiltViewModel
import dagger.hilt.android.qualifiers.ApplicationContext
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.io.File
import java.io.FileOutputStream
import javax.inject.Inject

sealed class CameraUiState {
    object Idle : CameraUiState()
    object Capturing : CameraUiState()
    object Processing : CameraUiState()
    object Success : CameraUiState()
    data class Error(val message: String) : CameraUiState()
}

@HiltViewModel
class CameraViewModel @Inject constructor(
    @ApplicationContext private val context: Context
) : ViewModel() {

    private val _uiState = MutableStateFlow<CameraUiState>(CameraUiState.Idle)
    val uiState: StateFlow<CameraUiState> = _uiState

    fun setIdle()       { _uiState.value = CameraUiState.Idle }
    fun setCapturing()  { _uiState.value = CameraUiState.Capturing }
    fun setError(msg: String) { _uiState.value = CameraUiState.Error(msg) }

    /**
     * Auto-scan pipeline: detect the paper (HSV bright + low-saturation mask) → perspective
     * warp to perfectly straighten → clean black-and-white scan. If the document is detected
     * reliably the user goes straight to Preview [onAuto]; otherwise we fall back to the
     * manual crop screen [onManual]. (The Preview screen still offers a "re-crop" button.)
     */
    fun processCaptured(onAuto: () -> Unit, onManual: () -> Unit) {
        _uiState.value = CameraUiState.Processing
        viewModelScope.launch(Dispatchers.IO) {
            try {
                val rawFile = File(context.cacheDir, "raw_capture.jpg")
                val raw = BitmapFactory.decodeFile(rawFile.absolutePath)
                if (raw == null) {
                    withContext(Dispatchers.Main) { setError("Αποτυχία φόρτωσης εικόνας") }
                    return@launch
                }

                val corners = DocumentDetector.detectDocument(raw)
                if (corners != null && DocumentDetector.isReliable(corners, raw)) {
                    val warped = PerspectiveCorrector.warpDocument(raw, corners)
                    val scan = DocumentScanner.cleanScan(warped)
                    val out = File(context.cacheDir, "cropped_capture.jpg")
                    FileOutputStream(out).use { scan.compress(Bitmap.CompressFormat.JPEG, 95, it) }
                    warped.recycle(); scan.recycle(); raw.recycle()
                    withContext(Dispatchers.Main) {
                        _uiState.value = CameraUiState.Success
                        onAuto()
                    }
                } else {
                    raw.recycle()
                    withContext(Dispatchers.Main) {
                        _uiState.value = CameraUiState.Idle
                        onManual()
                    }
                }
            } catch (e: Exception) {
                e.printStackTrace()
                withContext(Dispatchers.Main) { setError(e.message ?: "Σφάλμα επεξεργασίας") }
            }
        }
    }
}
