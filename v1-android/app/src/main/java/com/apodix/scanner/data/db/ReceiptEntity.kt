package com.apodix.scanner.data.db

import androidx.room.Entity
import androidx.room.PrimaryKey

@Entity(tableName = "receipts")
data class ReceiptEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val imagePath: String,
    val pdfPath: String,
    val ocrText: String,
    val description: String,
    val amount: Double,
    val category: String, // ReceiptCategory.id
    val createdAt: Long,   // when the receipt was scanned
    val thumbnailPath: String,
    val itemsJson: String = "",
    // ── Φάση Α: structured fields parsed once at save (queryable / no live re-parse) ──
    val transactionDate: Long = 0L,   // real purchase date (epoch millis); falls back to createdAt
    val storeName: String = "",       // recognized store, "" if unknown
    val paymentMethod: String = "",   // e.g. "Κάρτα Mastercard (χρεωστική)", "" if unknown
    val vat: Double = 0.0             // ΦΠΑ amount, 0.0 if unknown
)
