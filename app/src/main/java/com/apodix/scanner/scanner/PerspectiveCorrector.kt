package com.apodix.scanner.scanner

import android.graphics.Bitmap
import org.opencv.android.Utils
import org.opencv.core.Mat
import org.opencv.core.MatOfPoint2f
import org.opencv.core.Point
import org.opencv.core.Size
import org.opencv.imgproc.Imgproc
import kotlin.math.max
import kotlin.math.pow
import kotlin.math.sqrt

object PerspectiveCorrector {

    /**
     * Warps the perspective of the bitmap based on the 4 corner points.
     * Points must be in order: Top-Left, Top-Right, Bottom-Right, Bottom-Left.
     */
    fun warpDocument(bitmap: Bitmap, points: List<Point>): Bitmap {
        val srcMat = Mat()
        Utils.bitmapToMat(bitmap, srcMat)

        val tl = points[0]
        val tr = points[1]
        val br = points[2]
        val bl = points[3]

        // Calculate width of the new image
        val widthA = sqrt((br.x - bl.x).pow(2.0) + (br.y - bl.y).pow(2.0))
        val widthB = sqrt((tr.x - tl.x).pow(2.0) + (tr.y - tl.y).pow(2.0))
        val maxWidth = max(widthA, widthB).toInt()

        // Calculate height of the new image
        val heightA = sqrt((tr.x - br.x).pow(2.0) + (tr.y - br.y).pow(2.0))
        val heightB = sqrt((tl.x - bl.x).pow(2.0) + (tl.y - bl.y).pow(2.0))
        val maxHeight = max(heightA, heightB).toInt()

        val srcPoints = MatOfPoint2f(tl, tr, br, bl)
        val dstPoints = MatOfPoint2f(
            Point(0.0, 0.0),
            Point(maxWidth.toDouble() - 1, 0.0),
            Point(maxWidth.toDouble() - 1, maxHeight.toDouble() - 1),
            Point(0.0, maxHeight.toDouble() - 1)
        )

        // Get the perspective transform matrix
        val transformMatrix = Imgproc.getPerspectiveTransform(srcPoints, dstPoints)
        val dstMat = Mat()

        // Apply warp perspective
        Imgproc.warpPerspective(srcMat, dstMat, transformMatrix, Size(maxWidth.toDouble(), maxHeight.toDouble()))

        // Convert back to Bitmap
        val resultBitmap = Bitmap.createBitmap(maxWidth, maxHeight, Bitmap.Config.ARGB_8888)
        Utils.matToBitmap(dstMat, resultBitmap)

        // Clean up
        srcMat.release()
        dstMat.release()
        transformMatrix.release()
        srcPoints.release()
        dstPoints.release()

        return resultBitmap
    }
}
