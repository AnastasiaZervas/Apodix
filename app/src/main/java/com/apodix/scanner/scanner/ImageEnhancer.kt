package com.apodix.scanner.scanner

import android.graphics.Bitmap
import org.opencv.android.Utils
import org.opencv.core.Core
import org.opencv.core.Mat
import org.opencv.imgproc.Imgproc

object ImageEnhancer {

    enum class FilterType {
        ORIGINAL,
        MAGIC,   // CamScanner-style auto document enhance (default)
        BW,      // Black & White (Adaptive thresholding)
        BRIGHT   // Enhanced colors and contrast
    }

    /**
     * Enhances the bitmap image based on the selected filter type.
     */
    fun enhance(bitmap: Bitmap, filter: FilterType): Bitmap {
        if (filter == FilterType.ORIGINAL) {
            return bitmap.copy(bitmap.config ?: Bitmap.Config.ARGB_8888, true)
        }
        if (filter == FilterType.MAGIC) {
            return DocumentScanner.magicColor(bitmap)
        }

        val srcMat = Mat()
        Utils.bitmapToMat(bitmap, srcMat)
        val dstMat = Mat()

        when (filter) {
            FilterType.ORIGINAL -> {
                // Already handled
            }
            FilterType.BW -> {
                // Grayscale conversion
                Imgproc.cvtColor(srcMat, dstMat, Imgproc.COLOR_RGBA2GRAY)
                // Adaptive threshold to simulate paper scan
                Imgproc.adaptiveThreshold(
                    dstMat,
                    dstMat,
                    255.0,
                    Imgproc.ADAPTIVE_THRESH_GAUSSIAN_C,
                    Imgproc.THRESH_BINARY,
                    15,
                    12.0
                )
            }
            FilterType.BRIGHT -> {
                // Convert to YCrCb to enhance only the luminance channel (Y)
                val yCrCbMat = Mat()
                Imgproc.cvtColor(srcMat, yCrCbMat, Imgproc.COLOR_RGBA2RGB)
                Imgproc.cvtColor(yCrCbMat, yCrCbMat, Imgproc.COLOR_RGB2YCrCb)

                val channels = ArrayList<Mat>(3)
                Core.split(yCrCbMat, channels)

                // Apply CLAHE (Contrast Limited Adaptive Histogram Equalization) on Y channel
                val clahe = Imgproc.createCLAHE(2.0, org.opencv.core.Size(8.0, 8.0))
                clahe.apply(channels[0], channels[0])

                Core.merge(channels, yCrCbMat)
                Imgproc.cvtColor(yCrCbMat, dstMat, Imgproc.COLOR_YCrCb2RGB)
                Imgproc.cvtColor(dstMat, dstMat, Imgproc.COLOR_RGB2RGBA)

                // Clean up channels
                clahe.collectGarbage()
                for (ch in channels) {
                    ch.release()
                }
                yCrCbMat.release()
            }
        }

        val resultBitmap = Bitmap.createBitmap(bitmap.width, bitmap.height, Bitmap.Config.ARGB_8888)
        Utils.matToBitmap(dstMat, resultBitmap)

        // Clean up
        srcMat.release()
        dstMat.release()

        return resultBitmap
    }
}
