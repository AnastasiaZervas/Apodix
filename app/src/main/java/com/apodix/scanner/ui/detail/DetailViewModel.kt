package com.apodix.scanner.ui.detail

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.apodix.scanner.data.db.ReceiptEntity
import com.apodix.scanner.data.repository.ReceiptRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import java.io.File
import javax.inject.Inject

@HiltViewModel
class DetailViewModel @Inject constructor(
    private val repository: ReceiptRepository
) : ViewModel() {

    private val _receipt = MutableStateFlow<ReceiptEntity?>(null)
    val receipt: StateFlow<ReceiptEntity?> = _receipt

    fun loadReceipt(id: Long) {
        viewModelScope.launch {
            _receipt.value = repository.getReceiptById(id)
        }
    }

    fun deleteReceipt(onSuccess: () -> Unit) {
        val current = _receipt.value ?: return
        viewModelScope.launch {
            repository.deleteReceipt(current)
            
            // Delete actual image and pdf files
            try {
                val imgFile = File(current.imagePath)
                if (imgFile.exists()) imgFile.delete()
                
                val pdfFile = File(current.pdfPath)
                if (pdfFile.exists()) pdfFile.delete()
                
                val thumbFile = File(current.thumbnailPath)
                if (thumbFile.exists()) thumbFile.delete()
            } catch (e: Exception) {
                e.printStackTrace()
            }

            onSuccess()
        }
    }
}
