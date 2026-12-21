package com.apodix.scanner.data.repository

import com.apodix.scanner.data.db.ReceiptDao
import com.apodix.scanner.data.db.ReceiptEntity
import kotlinx.coroutines.flow.Flow
import javax.inject.Inject
import javax.inject.Singleton

@Singleton
class ReceiptRepository @Inject constructor(
    private val receiptDao: ReceiptDao
) {
    fun getAllReceipts(): Flow<List<ReceiptEntity>> = receiptDao.getAllReceipts()
    
    fun searchReceipts(query: String): Flow<List<ReceiptEntity>> = receiptDao.searchReceipts(query)
    
    fun getReceiptsByMonth(startTime: Long, endTime: Long): Flow<List<ReceiptEntity>> = 
        receiptDao.getReceiptsByMonth(startTime, endTime)
        
    suspend fun getReceiptById(id: Long): ReceiptEntity? = receiptDao.getReceiptById(id)
    
    suspend fun insertReceipt(receipt: ReceiptEntity): Long = receiptDao.insertReceipt(receipt)
    
    suspend fun updateReceipt(receipt: ReceiptEntity) = receiptDao.updateReceipt(receipt)
    
    suspend fun deleteReceipt(receipt: ReceiptEntity) = receiptDao.deleteReceipt(receipt)
    
    suspend fun deleteReceiptById(id: Long) = receiptDao.deleteReceiptById(id)
}
