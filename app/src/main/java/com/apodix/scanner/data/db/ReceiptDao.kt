package com.apodix.scanner.data.db

import androidx.room.Dao
import androidx.room.Delete
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import androidx.room.Update
import kotlinx.coroutines.flow.Flow

@Dao
interface ReceiptDao {
    @Query("SELECT * FROM receipts ORDER BY createdAt DESC")
    fun getAllReceipts(): Flow<List<ReceiptEntity>>

    @Query("SELECT * FROM receipts WHERE id = :id")
    suspend fun getReceiptById(id: Long): ReceiptEntity?

    @Query("SELECT * FROM receipts WHERE description LIKE '%' || :query || '%' OR ocrText LIKE '%' || :query || '%' OR category LIKE '%' || :query || '%' OR storeName LIKE '%' || :query || '%' ORDER BY transactionDate DESC")
    fun searchReceipts(query: String): Flow<List<ReceiptEntity>>

    // Groups by the REAL purchase date (transactionDate), not the scan date.
    @Query("SELECT * FROM receipts WHERE transactionDate >= :startTime AND transactionDate <= :endTime ORDER BY transactionDate DESC")
    fun getReceiptsByMonth(startTime: Long, endTime: Long): Flow<List<ReceiptEntity>>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertReceipt(receipt: ReceiptEntity): Long

    @Update
    suspend fun updateReceipt(receipt: ReceiptEntity)

    @Delete
    suspend fun deleteReceipt(receipt: ReceiptEntity)

    @Query("DELETE FROM receipts WHERE id = :id")
    suspend fun deleteReceiptById(id: Long)
}
