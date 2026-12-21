package com.apodix.scanner.ocr

import android.content.Context
import android.graphics.Bitmap
import android.util.Log
import com.apodix.scanner.BuildConfig
import com.googlecode.tesseract.android.TessBaseAPI
import dagger.hilt.android.qualifiers.ApplicationContext
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.opencv.android.Utils
import org.opencv.core.Mat
import org.opencv.imgproc.Imgproc
import java.io.File
import java.io.FileOutputStream
import javax.inject.Inject
import javax.inject.Singleton

@Singleton
class TesseractManager @Inject constructor(
    @ApplicationContext private val context: Context
) {
    private val dataPath = File(context.filesDir, "tesseract")
    private val tessDataPath = File(dataPath, "tessdata")

    companion object {
        private const val TAG = "ApodixOCR"
        // Bump this when traineddata assets change → forces re-copy to filesDir
        private const val TESSDATA_VERSION = 2
    }

    suspend fun initEngine() = withContext(Dispatchers.IO) {
        if (!tessDataPath.exists()) tessDataPath.mkdirs()

        val versionFile = File(dataPath, ".version")
        val currentVersion = versionFile.takeIf { it.exists() }?.readText()?.trim()?.toIntOrNull() ?: 0
        val force = currentVersion != TESSDATA_VERSION

        copyAsset("ell.traineddata", force)
        copyAsset("eng.traineddata", force)

        if (force) versionFile.writeText(TESSDATA_VERSION.toString())
    }

    private fun copyAsset(fileName: String, force: Boolean) {
        val destFile = File(tessDataPath, fileName)
        if (destFile.exists() && !force) return
        try {
            context.assets.open("tessdata/$fileName").use { inp ->
                FileOutputStream(destFile).use { out ->
                    val buf = ByteArray(8192)
                    var n: Int
                    while (inp.read(buf).also { n = it } != -1) out.write(buf, 0, n)
                    out.flush()
                }
            }
            Log.d(TAG, "Copied $fileName (${destFile.length()} bytes)")
        } catch (e: Exception) {
            Log.e(TAG, "Failed to copy $fileName", e)
        }
    }

    suspend fun recognizeText(bitmap: Bitmap): String = withContext(Dispatchers.IO) {
        initEngine()

        val processed = preprocessForOcr(bitmap)

        val api = TessBaseAPI()
        return@withContext try {
            val ok = api.init(dataPath.absolutePath + File.separator, "ell+eng", TessBaseAPI.OEM_LSTM_ONLY)
            if (!ok) {
                Log.e(TAG, "Tesseract init FAILED")
                processed.recycle()
                return@withContext ""
            }
            // PSM_AUTO performs layout analysis — best for full receipts
            api.pageSegMode = TessBaseAPI.PageSegMode.PSM_AUTO
            api.setVariable("preserve_interword_spaces", "1")
            api.setVariable("user_defined_dpi", "300")

            api.setImage(processed)
            val text = api.getUTF8Text() ?: ""
            val conf = api.meanConfidence()

            // Never dump recognized receipt text to logcat in release builds.
            if (BuildConfig.DEBUG) {
                Log.d(TAG, "═══════════ OCR RESULT (confidence=$conf) ═══════════")
                text.lines().forEach { Log.d(TAG, "│ $it") }
                Log.d(TAG, "═══════════════════════════════════════════════════")
            }

            api.recycle()
            processed.recycle()
            text
        } catch (e: Exception) {
            Log.e(TAG, "OCR exception", e)
            api.recycle()
            processed.recycle()
            ""
        }
    }

    /**
     * The image handed to OCR is already a clean, high-resolution, background-free black-and-white
     * scan produced by [com.apodix.scanner.scanner.DocumentScanner.cleanScan] (paper isolated +
     * Sauvola binarization). So preprocessing here is just a grayscale hand-off to Tesseract —
     * no second round of thresholding that could damage the already-crisp text.
     */
    private fun preprocessForOcr(src: Bitmap): Bitmap {
        return try {
            val mat = Mat()
            Utils.bitmapToMat(src, mat)
            val gray = Mat()
            Imgproc.cvtColor(mat, gray, Imgproc.COLOR_RGBA2GRAY)
            mat.release()
            val out = Bitmap.createBitmap(gray.cols(), gray.rows(), Bitmap.Config.ARGB_8888)
            Utils.matToBitmap(gray, out)
            gray.release()
            out
        } catch (e: Exception) {
            Log.e(TAG, "Preprocess failed, using original", e)
            src.copy(src.config ?: Bitmap.Config.ARGB_8888, false)
        }
    }
}
