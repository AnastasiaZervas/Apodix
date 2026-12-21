package com.apodix.scanner.ui.library

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.apodix.scanner.data.db.ReceiptEntity
import com.apodix.scanner.data.repository.ReceiptRepository
import com.apodix.scanner.domain.model.ReceiptCategory
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.*
import kotlinx.coroutines.launch
import java.io.File
import javax.inject.Inject

@HiltViewModel
class LibraryViewModel @Inject constructor(
    private val repository: ReceiptRepository
) : ViewModel() {

    private val _searchQuery = MutableStateFlow("")
    val searchQuery: StateFlow<String> = _searchQuery.asStateFlow()

    private val _selectedCategory = MutableStateFlow<ReceiptCategory?>(null)
    val selectedCategory: StateFlow<ReceiptCategory?> = _selectedCategory.asStateFlow()

    private val _isRefreshing = MutableStateFlow(false)
    val isRefreshing: StateFlow<Boolean> = _isRefreshing.asStateFlow()

    // Combined state for filtered receipts list
    val receipts: StateFlow<List<ReceiptEntity>> = combine(
        repository.getAllReceipts(),
        _searchQuery,
        _selectedCategory
    ) { allReceipts, query, category ->
        var list = allReceipts
        
        // Filter by category
        if (category != null) {
            list = list.filter { it.category == category.id }
        }
        
        // Filter by query
        if (query.isNotEmpty()) {
            list = list.filter {
                it.description.contains(query, ignoreCase = true) ||
                it.storeName.contains(query, ignoreCase = true) ||
                it.ocrText.contains(query, ignoreCase = true) ||
                String.format("%.2f", it.amount).contains(query)
            }
        }
        
        list
    }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())

    fun onSearchQueryChanged(query: String) {
        _searchQuery.value = query
    }

    fun onCategorySelected(category: ReceiptCategory?) {
        _selectedCategory.value = category
    }

    fun refresh() {
        viewModelScope.launch {
            _isRefreshing.value = true
            // Simulate brief database sync check
            kotlinx.coroutines.delay(500)
            _isRefreshing.value = false
        }
    }

    fun deleteReceipt(receipt: ReceiptEntity) {
        viewModelScope.launch {
            repository.deleteReceipt(receipt)
            // Delete image & pdf files
            try {
                val imgFile = File(receipt.imagePath)
                if (imgFile.exists()) imgFile.delete()
                
                val pdfFile = File(receipt.pdfPath)
                if (pdfFile.exists()) pdfFile.delete()
                
                val thumbFile = File(receipt.thumbnailPath)
                if (thumbFile.exists()) thumbFile.delete()
            } catch (e: Exception) {
                e.printStackTrace()
            }
        }
    }
}
