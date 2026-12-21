# Project-specific R8/ProGuard rules for Apodix.
# Release builds currently ship with minification disabled (see app/build.gradle.kts);
# these rules keep the native-backed libraries working if it is turned on.

# Tesseract4Android: JNI looks up Java fields/methods by name.
-keep class com.googlecode.tesseract.android.** { *; }

# OpenCV Java bindings call into native code by name.
-keep class org.opencv.** { *; }

# Strip verbose/debug logging from release builds.
-assumenosideeffects class android.util.Log {
    public static int v(...);
    public static int d(...);
}
