package com.apodix.scanner

import android.app.Application
import android.util.Log
import dagger.hilt.android.HiltAndroidApp
import org.opencv.android.OpenCVLoader

@HiltAndroidApp
class ApodixApp : Application() {
    override fun onCreate() {
        super.onCreate()
        
        // Initialize OpenCV
        if (OpenCVLoader.initDebug()) {
            Log.i("ApodixApp", "OpenCV initialized successfully.")
        } else {
            Log.e("ApodixApp", "OpenCV initialization failed.")
        }
    }
}
