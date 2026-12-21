package com.apodix.scanner.di

import android.content.Context
import androidx.room.Room
import androidx.room.migration.Migration
import androidx.sqlite.db.SupportSQLiteDatabase
import com.apodix.scanner.data.db.AppDatabase
import com.apodix.scanner.data.db.ReceiptDao
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.qualifiers.ApplicationContext
import dagger.hilt.components.SingletonComponent
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
object AppModule {

    // v2 → v3: add structured fields (Φάση Α). Old rows keep their data; transactionDate
    // is backfilled from createdAt so existing receipts still group into the correct month.
    private val MIGRATION_2_3 = object : Migration(2, 3) {
        override fun migrate(db: SupportSQLiteDatabase) {
            db.execSQL("ALTER TABLE receipts ADD COLUMN transactionDate INTEGER NOT NULL DEFAULT 0")
            db.execSQL("ALTER TABLE receipts ADD COLUMN storeName TEXT NOT NULL DEFAULT ''")
            db.execSQL("ALTER TABLE receipts ADD COLUMN paymentMethod TEXT NOT NULL DEFAULT ''")
            db.execSQL("ALTER TABLE receipts ADD COLUMN vat REAL NOT NULL DEFAULT 0")
            db.execSQL("UPDATE receipts SET transactionDate = createdAt")
        }
    }

    @Provides
    @Singleton
    fun provideDatabase(@ApplicationContext context: Context): AppDatabase {
        return Room.databaseBuilder(
            context.applicationContext,
            AppDatabase::class.java,
            "apodix_database"
        )
        .addMigrations(MIGRATION_2_3)
        .fallbackToDestructiveMigration()
        .build()
    }

    @Provides
    @Singleton
    fun provideReceiptDao(database: AppDatabase): ReceiptDao {
        return database.receiptDao()
    }
}
