package com.apodix.scanner.scanner

import android.graphics.Bitmap
import org.opencv.android.Utils
import org.opencv.core.Core
import org.opencv.core.CvType
import org.opencv.core.Mat
import org.opencv.core.Scalar
import org.opencv.core.Size
import org.opencv.imgproc.Imgproc

/**
 * High-level, CamScanner-style document pipeline:
 *   raw photo → auto detect & deskew → magic-color enhance → clean "scanned" bitmap.
 *
 * All steps fail soft: if a stage can't improve the image it returns the previous
 * result, so the user always ends up with a usable document.
 */
object DocumentScanner {

    /**
     * Full automatic processing used right after capture.
     * @return a deskewed + clean-scanned bitmap ready for OCR / PDF.
     */
    fun autoProcess(raw: Bitmap): Bitmap {
        val deskewed = autoDeskew(raw)
        return cleanScan(deskewed).also {
            if (deskewed !== raw && deskewed !== it) deskewed.recycle()
        }
    }

    /**
     * Professional "scanned document" output, proven on real receipts:
     *   1. upscale so the recognizer has generous detail
     *   2. isolate the white-paper region (HSV bright + low-saturation mask) and force
     *      everything outside it to pure white — removes the table / fingers / grain that
     *      a loose crop leaves behind
     *   3. Sauvola local adaptive binarization — crisp black text on white, robust to the
     *      uneven lighting of thermal receipts (the gold standard for receipt OCR)
     *
     * The result is a clean, high-contrast black-and-white page: looks like a real scanner,
     * has no background grain, and OCRs far better than the old colour "magic" filter.
     */
    fun cleanScan(warped: Bitmap): Bitmap {
        return try {
            val rgba = Mat()
            Utils.bitmapToMat(warped, rgba)
            val bgr = Mat()
            Imgproc.cvtColor(rgba, bgr, Imgproc.COLOR_RGBA2BGR)
            rgba.release()

            // 1. Upscale to a generous width for OCR detail
            val targetWidth = 1600.0
            if (bgr.cols() < targetWidth) {
                val r = targetWidth / bgr.cols()
                Imgproc.resize(bgr, bgr, Size(targetWidth, bgr.rows() * r), 0.0, 0.0, Imgproc.INTER_CUBIC)
            }

            // 2. Paper mask (re-computed on the warped crop → self-contained, robust to loose crops)
            val mask = DocumentDetector.paperMask(bgr, satMax = 80.0)

            // 3. Sauvola binarization on grayscale
            val gray = Mat()
            Imgproc.cvtColor(bgr, gray, Imgproc.COLOR_BGR2GRAY)
            bgr.release()
            val binary = sauvola(gray, window = 41, k = 0.3)
            gray.release()

            // 4. Force everything outside the paper to white (erode first to drop ragged edge)
            if (mask != null) {
                val eroded = Mat()
                Imgproc.erode(
                    mask, eroded,
                    Imgproc.getStructuringElement(Imgproc.MORPH_ELLIPSE, Size(9.0, 9.0))
                )
                mask.release()
                val outside = Mat()
                Core.bitwise_not(eroded, outside)
                eroded.release()
                binary.setTo(Scalar(255.0), outside)
                outside.release()
            }

            val out = Bitmap.createBitmap(binary.cols(), binary.rows(), Bitmap.Config.ARGB_8888)
            Utils.matToBitmap(binary, out)
            binary.release()
            out
        } catch (e: Exception) {
            e.printStackTrace()
            warped.copy(warped.config ?: Bitmap.Config.ARGB_8888, true)
        }
    }

    /**
     * Sauvola adaptive threshold: T(x,y) = m(x,y) · (1 + k·(σ(x,y)/R − 1)), computed with
     * box-filter integral images so it runs fast on a full-resolution page. Returns a
     * CV_8UC1 mask (255 = paper/white, 0 = ink/black).
     */
    private fun sauvola(gray: Mat, window: Int, k: Double, R: Double = 128.0): Mat {
        val g = Mat()
        gray.convertTo(g, CvType.CV_32F)
        val ksize = Size(window.toDouble(), window.toDouble())

        val mean = Mat()
        Imgproc.boxFilter(g, mean, CvType.CV_32F, ksize)

        val gSq = Mat()
        Core.multiply(g, g, gSq)
        val sqMean = Mat()
        Imgproc.boxFilter(gSq, sqMean, CvType.CV_32F, ksize)
        gSq.release()

        val meanSq = Mat()
        Core.multiply(mean, mean, meanSq)
        val variance = Mat()
        Core.subtract(sqMean, meanSq, variance)
        sqMean.release(); meanSq.release()
        Core.max(variance, Scalar(0.0), variance)
        val std = Mat()
        Core.sqrt(variance, std)
        variance.release()

        // T = mean * (1 + k*(std/R - 1))
        Core.divide(std, Scalar(R), std)
        Core.subtract(std, Scalar(1.0), std)
        Core.multiply(std, Scalar(k), std)
        Core.add(std, Scalar(1.0), std)
        val t = Mat()
        Core.multiply(mean, std, t)
        mean.release(); std.release()

        val out = Mat()
        Core.compare(g, t, out, Core.CMP_GT)   // 255 where pixel brighter than local threshold
        g.release(); t.release()
        return out
    }

    /** Detects the document and warps it flat. Falls back to the original if detection is weak. */
    fun autoDeskew(raw: Bitmap): Bitmap {
        return try {
            val corners = DocumentDetector.detectDocument(raw)
            if (DocumentDetector.isReliable(corners, raw) && corners != null) {
                PerspectiveCorrector.warpDocument(raw, corners)
            } else {
                raw
            }
        } catch (e: Exception) {
            e.printStackTrace()
            raw
        }
    }

    /**
     * "Magic color": removes shadows / uneven lighting and produces a crisp, evenly-lit
     * document with a clean near-white background while preserving color where it matters.
     *
     * Technique: estimate the background illumination via a large morphological close,
     * divide the source by it to flatten lighting, then apply CLAHE + a gentle contrast
     * curve. This mirrors what commercial scanners do.
     */
    fun magicColor(src: Bitmap): Bitmap {
        return try {
            val rgba = Mat()
            Utils.bitmapToMat(src, rgba)

            val rgb = Mat()
            Imgproc.cvtColor(rgba, rgb, Imgproc.COLOR_RGBA2RGB)
            rgba.release()

            // 1. Edge-preserving denoise FIRST (kills paper/sensor grain before we boost it)
            val denoised = Mat()
            Imgproc.bilateralFilter(rgb, denoised, 9, 60.0, 60.0)
            rgb.release()

            // 2. Flatten illumination per channel using a SMOOTH background estimate.
            //    Smoothing the background (large Gaussian) avoids amplifying noise.
            val channels = ArrayList<Mat>(3)
            Core.split(denoised, channels)
            val kernel = Imgproc.getStructuringElement(Imgproc.MORPH_ELLIPSE, Size(31.0, 31.0))
            for (ch in channels) {
                val bg = Mat()
                Imgproc.morphologyEx(ch, bg, Imgproc.MORPH_CLOSE, kernel)
                Imgproc.GaussianBlur(bg, bg, Size(0.0, 0.0), 11.0)
                val norm = Mat()
                Core.divide(ch, bg, norm, 255.0)
                norm.copyTo(ch)
                bg.release(); norm.release()
            }
            Core.merge(channels, denoised)
            for (ch in channels) ch.release()
            kernel.release()

            // 3. Mild local contrast (CLAHE) on luminance only
            val ycrcb = Mat()
            Imgproc.cvtColor(denoised, ycrcb, Imgproc.COLOR_RGB2YCrCb)
            val yc = ArrayList<Mat>(3)
            Core.split(ycrcb, yc)
            val clahe = Imgproc.createCLAHE(1.5, Size(8.0, 8.0))
            clahe.apply(yc[0], yc[0])
            clahe.collectGarbage()
            Core.merge(yc, ycrcb)
            for (m in yc) m.release()
            Imgproc.cvtColor(ycrcb, denoised, Imgproc.COLOR_YCrCb2RGB)
            ycrcb.release()

            // 4. Gentle contrast / brightness lift for the clean "scanned paper" look
            denoised.convertTo(denoised, -1, 1.10, 6.0)

            val rgbaOut = Mat()
            Imgproc.cvtColor(denoised, rgbaOut, Imgproc.COLOR_RGB2RGBA)
            denoised.release()

            val out = Bitmap.createBitmap(rgbaOut.cols(), rgbaOut.rows(), Bitmap.Config.ARGB_8888)
            Utils.matToBitmap(rgbaOut, out)
            rgbaOut.release()
            out
        } catch (e: Exception) {
            e.printStackTrace()
            src.copy(src.config ?: Bitmap.Config.ARGB_8888, true)
        }
    }
}
