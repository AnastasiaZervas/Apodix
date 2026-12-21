package com.apodix.scanner.domain.model

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class ReceiptCategoryTest {

    @Test
    fun classify_matchesKeywordRootsRegardlessOfAccents() {
        assertEquals(ReceiptCategory.PHARMACY, ReceiptCategory.classify("Φαρμακείο Παπαδοπούλου"))
    }

    @Test
    fun classify_foldsLatinLookAlikeLettersProducedByOcr() {
        // "ΦΑΡΜΑΚΕΙΟ" where OCR emitted Latin A, P, M, K, E, I, O
        assertEquals(ReceiptCategory.PHARMACY, ReceiptCategory.classify("ΦAPMAKEIO"))
    }

    @Test
    fun classify_requiresWholeWordForShortKeywords() {
        // "ΑΒ" (a supermarket chain) must not match inside an unrelated token
        assertEquals(ReceiptCategory.OTHER, ReceiptCategory.classify("REF 1ABBQZ"))
    }

    @Test
    fun classify_returnsOtherWhenNothingMatches() {
        assertEquals(ReceiptCategory.OTHER, ReceiptCategory.classify("12345"))
    }

    @Test
    fun fromId_roundTripsEveryCategoryAndDefaultsToOther() {
        ReceiptCategory.entries.forEach { assertEquals(it, ReceiptCategory.fromId(it.id)) }
        assertEquals(ReceiptCategory.OTHER, ReceiptCategory.fromId("does-not-exist"))
    }
}

class GreekBrandDatabaseTest {

    @Test
    fun match_findsBrandAcrossGreekAndLatinSpellings() {
        assertEquals("Σκλαβενίτης", GreekBrandDatabase.match("SKLAVENITIS ΑΕ")?.displayName)
        assertEquals("Σκλαβενίτης", GreekBrandDatabase.match("Σκλαβενίτης")?.displayName)
    }

    @Test
    fun match_returnsNullForUnknownText() {
        assertNull(GreekBrandDatabase.match("ΑΓΝΩΣΤΟ ΚΑΤΑΣΤΗΜΑ ΧΨΖ"))
    }

    @Test
    fun logoUrl_isNullWithoutDomain() {
        assertNull(GreekBrandDatabase.logoUrl(null))
    }
}
