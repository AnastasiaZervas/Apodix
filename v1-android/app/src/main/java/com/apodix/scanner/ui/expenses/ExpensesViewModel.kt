package com.apodix.scanner.ui.expenses

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.apodix.scanner.data.db.ReceiptEntity
import com.apodix.scanner.data.repository.ReceiptRepository
import com.apodix.scanner.domain.model.ReceiptCategory
import com.apodix.scanner.ocr.ReceiptParser
import com.apodix.scanner.ui.components.PieChartSlice
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.flow.*
import kotlinx.coroutines.launch
import java.util.Calendar
import javax.inject.Inject

sealed class MonthlyComparison {
    data class Saved(val diffAmount: Double) : MonthlyComparison()
    data class Exceeded(val diffAmount: Double) : MonthlyComparison()
    object Equal : MonthlyComparison()
    object NoData : MonthlyComparison()
}

@HiltViewModel
class ExpensesViewModel @Inject constructor(
    private val repository: ReceiptRepository
) : ViewModel() {

    private val _selectedMonth = MutableStateFlow<Calendar>(Calendar.getInstance())
    val selectedMonth: StateFlow<Calendar> = _selectedMonth.asStateFlow()

    // Query bounds for current month
    private val dateRange = _selectedMonth.map { cal ->
        val startCal = (cal.clone() as Calendar).apply {
            set(Calendar.DAY_OF_MONTH, 1)
            set(Calendar.HOUR_OF_DAY, 0)
            set(Calendar.MINUTE, 0)
            set(Calendar.SECOND, 0)
            set(Calendar.MILLISECOND, 0)
        }
        val endCal = (cal.clone() as Calendar).apply {
            set(Calendar.DAY_OF_MONTH, cal.getActualMaximum(Calendar.DAY_OF_MONTH))
            set(Calendar.HOUR_OF_DAY, 23)
            set(Calendar.MINUTE, 59)
            set(Calendar.SECOND, 59)
            set(Calendar.MILLISECOND, 999)
        }
        startCal.timeInMillis to endCal.timeInMillis
    }

    // Receipts of the current month
    @OptIn(ExperimentalCoroutinesApi::class)
    val monthlyReceipts: StateFlow<List<ReceiptEntity>> = dateRange.flatMapLatest { (start, end) ->
        repository.getReceiptsByMonth(start, end)
    }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())

    // Total expenses of current month
    val totalExpenses: StateFlow<Double> = monthlyReceipts.map { list ->
        list.sumOf { it.amount }
    }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), 0.0)

    // Pie chart slices (only categories with expenses > 0.0)
    val pieChartSlices: StateFlow<List<PieChartSlice>> = monthlyReceipts.map { list ->
        list.groupBy { it.category }
            .map { (catId, items) ->
                val category = ReceiptCategory.fromId(catId)
                PieChartSlice(
                    category = category,
                    amount = items.sumOf { it.amount },
                    color = category.color
                )
            }.sortedByDescending { it.amount }
    }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())

    // Month-over-month comparison status
    private val previousMonthRange = _selectedMonth.map { cal ->
        val prevCal = (cal.clone() as Calendar).apply {
            add(Calendar.MONTH, -1)
            set(Calendar.DAY_OF_MONTH, 1)
            set(Calendar.HOUR_OF_DAY, 0)
            set(Calendar.MINUTE, 0)
            set(Calendar.SECOND, 0)
            set(Calendar.MILLISECOND, 0)
        }
        val prevEndCal = (prevCal.clone() as Calendar).apply {
            set(Calendar.DAY_OF_MONTH, prevCal.getActualMaximum(Calendar.DAY_OF_MONTH))
            set(Calendar.HOUR_OF_DAY, 23)
            set(Calendar.MINUTE, 59)
            set(Calendar.SECOND, 59)
            set(Calendar.MILLISECOND, 999)
        }
        prevCal.timeInMillis to prevEndCal.timeInMillis
    }

    @OptIn(ExperimentalCoroutinesApi::class)
    private val previousMonthTotal: Flow<Double> = previousMonthRange.flatMapLatest { (start, end) ->
        repository.getReceiptsByMonth(start, end).map { list -> list.sumOf { it.amount } }
    }

    val comparisonStatus: StateFlow<MonthlyComparison> = combine(
        totalExpenses,
        previousMonthTotal,
        monthlyReceipts
    ) { currentTotal, prevTotal, list ->
        if (list.isEmpty()) return@combine MonthlyComparison.NoData

        // Check if there are any receipts in the database before last month to avoid false zero comparison
        // Let's just compare if prevTotal is 0.0 but we had some receipts or not
        if (prevTotal == 0.0) {
            MonthlyComparison.NoData
        } else {
            val diff = currentTotal - prevTotal
            when {
                diff < 0.0 -> MonthlyComparison.Saved(-diff)
                diff > 0.0 -> MonthlyComparison.Exceeded(diff)
                else -> MonthlyComparison.Equal
            }
        }
    }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), MonthlyComparison.NoData)

    // Top products purchased across all receipts in the selected month
    data class TopProduct(val name: String, val totalSpent: Double, val count: Int)

    val topProducts: StateFlow<List<TopProduct>> = monthlyReceipts.map { list ->
        val productMap = mutableMapOf<String, Pair<Double, Int>>() // name → (total, count)
        for (receipt in list) {
            val items = ReceiptParser.deserializeItems(receipt.itemsJson)
            for (item in items) {
                val key = item.name.trim().lowercase().replaceFirstChar { it.uppercase() }
                val existing = productMap[key] ?: (0.0 to 0)
                productMap[key] = (existing.first + item.price) to (existing.second + 1)
            }
        }
        productMap.entries
            .sortedByDescending { it.value.first }
            .take(5)
            .map { TopProduct(it.key, it.value.first, it.value.second) }
    }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())

    fun navigateToPreviousMonth() {
        val current = _selectedMonth.value.clone() as Calendar
        current.add(Calendar.MONTH, -1)
        _selectedMonth.value = current
    }

    fun navigateToNextMonth() {
        val current = _selectedMonth.value.clone() as Calendar
        current.add(Calendar.MONTH, 1)
        _selectedMonth.value = current
    }
}
