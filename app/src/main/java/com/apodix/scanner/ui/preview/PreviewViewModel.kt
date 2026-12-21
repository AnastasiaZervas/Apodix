package com.apodix.scanner.ui.preview

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.media.ThumbnailUtils
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.apodix.scanner.BuildConfig
import com.apodix.scanner.data.db.ReceiptEntity
import com.apodix.scanner.data.repository.ReceiptRepository
import com.apodix.scanner.domain.model.ReceiptCategory
import com.apodix.scanner.ocr.ReceiptParser
import com.apodix.scanner.ocr.TesseractManager
import com.apodix.scanner.pdf.PdfGenerator
import com.apodix.scanner.scanner.ImageEnhancer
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

@HiltViewModel
class PreviewViewModel @Inject constructor(
    @ApplicationContext private val context: Context,
    private val repository: ReceiptRepository,
    private val tesseractManager: TesseractManager,
    private val pdfGenerator: PdfGenerator
) : ViewModel() {

    private val _croppedBitmap = MutableStateFlow<Bitmap?>(null)
    val croppedBitmap: StateFlow<Bitmap?> = _croppedBitmap

    private val _enhancedBitmap = MutableStateFlow<Bitmap?>(null)
    val enhancedBitmap: StateFlow<Bitmap?> = _enhancedBitmap

    private val _filterType = MutableStateFlow(ImageEnhancer.FilterType.ORIGINAL)
    val filterType: StateFlow<ImageEnhancer.FilterType> = _filterType

    private val _isOcrProcessing = MutableStateFlow(false)
    val isOcrProcessing: StateFlow<Boolean> = _isOcrProcessing

    // Metadata Fields
    val description = MutableStateFlow("")
    val amount = MutableStateFlow("")
    val selectedCategory = MutableStateFlow(ReceiptCategory.OTHER)
    val receiptItems = MutableStateFlow<List<com.apodix.scanner.ocr.ReceiptItem>>(emptyList())

    // Rich analysis fields surfaced on the Preview screen right after OCR
    val storeName = MutableStateFlow<String?>(null)
    val brand = MutableStateFlow<com.apodix.scanner.domain.model.GreekBrandDatabase.BrandInfo?>(null)
    val paymentMethod = MutableStateFlow<String?>(null)
    val transactionDate = MutableStateFlow<String?>(null)
    val vatAmount = MutableStateFlow<Double?>(null)
    
    // Raw OCR text for indexing
    private var ocrText = ""

    // Structured fields parsed once during OCR, persisted on save (Φάση Α)
    private var parsedStoreName = ""
    private var parsedPaymentMethod = ""
    private var parsedVat = 0.0
    private var parsedTxnMillis: Long? = null

    private val _isSaving = MutableStateFlow(false)
    val isSaving: StateFlow<Boolean> = _isSaving

    fun loadCroppedImage() {
        viewModelScope.launch(Dispatchers.IO) {
            val file = File(context.cacheDir, "cropped_capture.jpg")
            if (file.exists()) {
                val bitmap = BitmapFactory.decodeFile(file.absolutePath)
                if (bitmap != null) {
                    _croppedBitmap.value = bitmap
                    
                    // Apply default filter (Original on start)
                    _enhancedBitmap.value = bitmap.copy(bitmap.config ?: Bitmap.Config.ARGB_8888, true)
                    
                    // Trigger OCR immediately
                    runOcr(bitmap)
                }
            }
        }
    }

    fun applyFilter(filter: ImageEnhancer.FilterType) {
        val base = _croppedBitmap.value ?: return
        _filterType.value = filter
        
        viewModelScope.launch(Dispatchers.IO) {
            val enhanced = ImageEnhancer.enhance(base, filter)
            _enhancedBitmap.value = enhanced
        }
    }

    private fun runOcr(bitmap: Bitmap) {
        _isOcrProcessing.value = true
        viewModelScope.launch(Dispatchers.Default) {
            try {
                // Initialize & run OCR (Greek + English)
                val recognized = tesseractManager.recognizeText(bitmap)
                ocrText = recognized

                // Parse metadata
                val parsedCategory = ReceiptParser.extractCategory(recognized)
                val parsedAmount = ReceiptParser.extractAmount(recognized)
                val parsedDescription = ReceiptParser.extractDescription(recognized, parsedCategory, parsedAmount)
                val parsedItems = ReceiptParser.extractItems(recognized, parsedAmount)

                // Structured fields stored once (queryable, no live re-parse later)
                val parsedBrand = ReceiptParser.matchBrand(recognized)
                parsedStoreName = ReceiptParser.extractStoreNameOrGeneric(recognized) ?: ""
                parsedPaymentMethod = ReceiptParser.extractPaymentMethod(recognized) ?: ""
                parsedVat = ReceiptParser.extractVat(recognized) ?: 0.0
                parsedTxnMillis = ReceiptParser.extractTransactionDateMillis(recognized)
                val parsedTxnLabel = ReceiptParser.extractTransactionDate(recognized)

                // Receipt contents are personal financial data: log them in debug builds only.
                if (BuildConfig.DEBUG) {
                    android.util.Log.d("ApodixOCR", "Parsed: amount=$parsedAmount category=${parsedCategory.displayName} store='${parsedStoreName}' brand=${parsedBrand?.displayName} pay='${parsedPaymentMethod}' vat=$parsedVat items=${parsedItems.size}")
                    parsedItems.forEach { android.util.Log.d("ApodixOCR", "  • ${it.name} x${it.quantity} = €${it.price}") }
                }

                withContext(Dispatchers.Main) {
                    description.value = parsedDescription
                    amount.value = parsedAmount?.let { String.format(java.util.Locale.US, "%.2f", it) } ?: ""
                    selectedCategory.value = parsedCategory
                    receiptItems.value = parsedItems
                    brand.value = parsedBrand
                    storeName.value = parsedStoreName.ifBlank { null }
                    paymentMethod.value = parsedPaymentMethod.ifBlank { null }
                    transactionDate.value = parsedTxnLabel
                    vatAmount.value = if (parsedVat > 0.0) parsedVat else null
                    _isOcrProcessing.value = false
                }
            } catch (e: Exception) {
                e.printStackTrace()
                withContext(Dispatchers.Main) {
                    _isOcrProcessing.value = false
                }
            }
        }
    }

    fun saveReceipt(onSuccess: () -> Unit) {
        val bitmap = _enhancedBitmap.value ?: return
        _isSaving.value = true

        viewModelScope.launch(Dispatchers.IO) {
            try {
                val timestamp = System.currentTimeMillis()
                val fileName = "receipt_$timestamp"

                // Create permanent folder for receipt images
                val imagesDir = File(context.filesDir, "receipt_images")
                if (!imagesDir.exists()) imagesDir.mkdirs()
                
                val imageFile = File(imagesDir, "$fileName.jpg")
                FileOutputStream(imageFile).use { out ->
                    bitmap.compress(Bitmap.CompressFormat.JPEG, 90, out)
                }

                // Generate small thumbnail for list views
                val thumbDir = File(context.filesDir, "receipt_thumbnails")
                if (!thumbDir.exists()) thumbDir.mkdirs()
                
                val thumbFile = File(thumbDir, "$fileName.jpg")
                val thumbnail = ThumbnailUtils.extractThumbnail(bitmap, 150, 150)
                FileOutputStream(thumbFile).use { out ->
                    thumbnail.compress(Bitmap.CompressFormat.JPEG, 85, out)
                }
                thumbnail.recycle()

                // Generate PDF (A4 scale)
                val pdfPath = pdfGenerator.generatePdf(bitmap, fileName)

                // Insert into Database
                val entity = ReceiptEntity(
                    imagePath = imageFile.absolutePath,
                    pdfPath = pdfPath,
                    ocrText = ocrText,
                    description = description.value.ifBlank { "Απόδειξη" },
                    amount = amount.value.toDoubleOrNull() ?: 0.0,
                    category = selectedCategory.value.id,
                    createdAt = timestamp,
                    thumbnailPath = thumbFile.absolutePath,
                    itemsJson = ReceiptParser.serializeItems(receiptItems.value),
                    transactionDate = parsedTxnMillis ?: timestamp,
                    storeName = parsedStoreName,
                    paymentMethod = parsedPaymentMethod,
                    vat = parsedVat
                )

                repository.insertReceipt(entity)

                withContext(Dispatchers.Main) {
                    _isSaving.value = false
                    onSuccess()
                }
            } catch (e: Exception) {
                e.printStackTrace()
                withContext(Dispatchers.Main) {
                    _isSaving.value = false
                }
            }
        }
    }
}
