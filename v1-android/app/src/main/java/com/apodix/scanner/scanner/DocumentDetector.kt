package com.apodix.scanner.scanner

import android.graphics.Bitmap
import android.util.Log
import org.opencv.android.Utils
import org.opencv.core.*
import org.opencv.imgproc.Imgproc
import java.util.ArrayList
import kotlin.math.abs

object DocumentDetector {

    private const val TAG = "ApodixOCR"

    /**
     * Detects a sheet of paper (a receipt) by isolating the bright, low-saturation region
     * (white paper) from a darker / coloured background, then returning the corners of its
     * minimum-area rectangle.
     *
     * This deliberately replaces the old multi-strategy Canny/Otsu contour search, which
     * tended to lock onto the largest quad in frame (the table) rather than the receipt.
     * White paper on almost any surface is reliably the brightest, least-saturated blob, so
     * an HSV value+saturation mask isolates it cleanly — even with fingers holding it.
     *
     * @return points ordered TL, TR, BR, BL in the ORIGINAL bitmap's coordinates, or null.
     */
    fun detectDocument(bitmap: Bitmap): List<Point>? {
        val mat = Mat()
        Utils.bitmapToMat(bitmap, mat)

        // Work at ≤1000px on the long side for speed + stable thresholds
        val longSide = maxOf(mat.rows(), mat.cols()).toDouble()
        val ratio = if (longSide > 1000.0) 1000.0 / longSide else 1.0
        val resized = Mat()
        Imgproc.resize(mat, resized, Size(mat.cols() * ratio, mat.rows() * ratio))
        mat.release()

        val bgr = Mat()
        Imgproc.cvtColor(resized, bgr, Imgproc.COLOR_RGBA2BGR)
        resized.release()
        val frameArea = bgr.rows().toDouble() * bgr.cols()

        val contour = largestPaperContour(bgr, satMax = 70.0)
        bgr.release()
        if (contour == null) {
            Log.d(TAG, "detectDocument: no paper region found")
            return null
        }

        val area = Imgproc.contourArea(contour)
        Log.d(TAG, "detectDocument: paper area=${area.toInt()} (${((area / frameArea) * 100).toInt()}% of frame)")
        if (area < frameArea * 0.05) {
            contour.release()
            return null
        }

        val c2f = MatOfPoint2f(*contour.toArray())
        contour.release()
        val rect = Imgproc.minAreaRect(c2f)
        c2f.release()

        val box = arrayOfNulls<Point>(4)
        rect.points(box)
        val pts = box.filterNotNull().map { Point(it.x / ratio, it.y / ratio) }
        if (pts.size != 4) return null
        return sortPoints(pts)
    }

    /**
     * Builds a binary mask of the white-paper region (bright AND low-saturation, which
     * excludes skin/fingers, coloured backgrounds and reflections), cleans it up, and
     * returns the LARGEST external contour. Caller owns and must release the result.
     */
    private fun largestPaperContour(bgr: Mat, satMax: Double): MatOfPoint? {
        val hsv = Mat()
        Imgproc.cvtColor(bgr, hsv, Imgproc.COLOR_BGR2HSV)
        val ch = ArrayList<Mat>(3)
        Core.split(hsv, ch)
        hsv.release()
        val s = ch[1]
        val v = ch[2]

        // bright regions via Otsu on a blurred value channel
        val vBlur = Mat()
        Imgproc.GaussianBlur(v, vBlur, Size(7.0, 7.0), 0.0)
        val vTh = Mat()
        Imgproc.threshold(vBlur, vTh, 0.0, 255.0, Imgproc.THRESH_BINARY + Imgproc.THRESH_OTSU)
        vBlur.release()

        // low-saturation (white / grey) regions: S <= satMax
        val sTh = Mat()
        Imgproc.threshold(s, sTh, satMax, 255.0, Imgproc.THRESH_BINARY_INV)
        for (m in ch) m.release()

        val mask = Mat()
        Core.bitwise_and(vTh, sTh, mask)
        vTh.release(); sTh.release()

        val k = Imgproc.getStructuringElement(Imgproc.MORPH_ELLIPSE, Size(25.0, 25.0))
        Imgproc.morphologyEx(mask, mask, Imgproc.MORPH_CLOSE, k)
        Imgproc.morphologyEx(mask, mask, Imgproc.MORPH_OPEN, k)
        k.release()

        val contours = ArrayList<MatOfPoint>()
        val hierarchy = Mat()
        Imgproc.findContours(mask, contours, hierarchy, Imgproc.RETR_EXTERNAL, Imgproc.CHAIN_APPROX_SIMPLE)
        hierarchy.release()
        mask.release()
        if (contours.isEmpty()) return null

        val largest = contours.maxByOrNull { Imgproc.contourArea(it) }
        for (c in contours) if (c !== largest) c.release()
        return largest
    }

    /**
     * Filled binary mask (CV_8UC1, 255 = paper) of the largest paper region in [bgr].
     * Used by the enhancer to force everything outside the paper to clean white.
     * Caller owns and must release the result.
     */
    fun paperMask(bgr: Mat, satMax: Double): Mat? {
        val contour = largestPaperContour(bgr, satMax) ?: return null
        val filled = Mat.zeros(bgr.size(), CvType.CV_8UC1)
        Imgproc.drawContours(filled, listOf(contour), -1, Scalar(255.0), -1)
        contour.release()
        return filled
    }

    /** Orders points: Top-Left, Top-Right, Bottom-Right, Bottom-Left. */
    fun sortPoints(points: List<Point>): List<Point> {
        if (points.size != 4) return points
        val bySum = points.sortedBy { it.x + it.y }
        val byDiff = points.sortedBy { it.y - it.x }
        return listOf(bySum.first(), byDiff.first(), bySum.last(), byDiff.last())
    }

    /** True if the quad is a believable document (covers a good area, not the whole frame). */
    fun isReliable(points: List<Point>?, bitmap: Bitmap): Boolean {
        if (points == null || points.size != 4) return false
        val quadArea = polygonArea(points)
        val frameArea = bitmap.width.toDouble() * bitmap.height
        return quadArea in (frameArea * 0.05)..(frameArea * 0.99)
    }

    private fun polygonArea(p: List<Point>): Double {
        var area = 0.0
        for (i in p.indices) {
            val j = (i + 1) % p.size
            area += p[i].x * p[j].y - p[j].x * p[i].y
        }
        return abs(area) / 2.0
    }
}
