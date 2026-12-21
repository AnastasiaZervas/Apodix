package com.apodix.scanner.pdf

import android.content.Context
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Matrix
import android.graphics.Paint
import android.graphics.pdf.PdfDocument
import dagger.hilt.android.qualifiers.ApplicationContext
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import java.io.File
import java.io.FileOutputStream
import javax.inject.Inject
import javax.inject.Singleton

@Singleton
class PdfGenerator @Inject constructor(
    @ApplicationContext private val context: Context
) {
    // Longest side of the PDF page in px — keeps files small while staying crisp.
    private val MAX_LONG_SIDE = 2200

    /**
     * Generates a 1-page PDF whose page is exactly the shape of the receipt — the document
     * fills the whole page edge-to-edge with NO white margins, exactly like a professional
     * scanner app (CamScanner). Opening the PDF shows only the receipt, nothing else.
     * Returns the absolute file path.
     */
    suspend fun generatePdf(bitmap: Bitmap, fileName: String): String = withContext(Dispatchers.IO) {
        // Page = the receipt's own aspect ratio, scaled down only if larger than MAX_LONG_SIDE.
        val longSide = maxOf(bitmap.width, bitmap.height)
        val scale = if (longSide > MAX_LONG_SIDE) MAX_LONG_SIDE.toFloat() / longSide else 1f
        val pageW = (bitmap.width * scale).toInt().coerceAtLeast(1)
        val pageH = (bitmap.height * scale).toInt().coerceAtLeast(1)

        val pdfDocument = PdfDocument()
        val pageInfo = PdfDocument.PageInfo.Builder(pageW, pageH, 1).create()
        val page = pdfDocument.startPage(pageInfo)

        val canvas: Canvas = page.canvas
        canvas.drawColor(Color.WHITE)

        val paint = Paint().apply {
            isAntiAlias = true
            isFilterBitmap = true
            isDither = true
        }

        // Fill the entire page with the receipt (edge-to-edge)
        val matrix = Matrix().apply { postScale(scale, scale) }
        canvas.drawBitmap(bitmap, matrix, paint)
        pdfDocument.finishPage(page)

        // Save PDF to external files directory (so it is easily shareable)
        val pdfDir = File(context.getExternalFilesDir(null), "Receipts")
        if (!pdfDir.exists()) {
            pdfDir.mkdirs()
        }
        
        val pdfFile = File(pdfDir, "$fileName.pdf")
        try {
            FileOutputStream(pdfFile).use { out ->
                pdfDocument.writeTo(out)
            }
        } catch (e: Exception) {
            e.printStackTrace()
        } finally {
            pdfDocument.close()
        }

        return@withContext pdfFile.absolutePath
    }
}
