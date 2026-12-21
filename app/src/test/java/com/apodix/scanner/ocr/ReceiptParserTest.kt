package com.apodix.scanner.ocr

import com.apodix.scanner.domain.model.ReceiptCategory
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.util.Calendar

class ReceiptParserTest {

    // ── Amount ───────────────────────────────────────────────────────────────────

    @Test
    fun extractAmount_prefersTotalKeywordLine() {
        val text = """
            ΣΚΛΑΒΕΝΙΤΗΣ
            ΓΑΛΑ ΦΡΕΣΚΟ 1,80
            ΨΩΜΙ 0,90
            ΣΥΝΟΛΟ 12,40
        """.trimIndent()

        assertEquals(12.40, ReceiptParser.extractAmount(text)!!, 0.001)
    }

    @Test
    fun extractAmount_readsAmountPrintedOnLineBelowKeyword() {
        val text = "ΣΥΝΟΛΟ\n23,45\nΕΥΧΑΡΙΣΤΟΥΜΕ"

        assertEquals(23.45, ReceiptParser.extractAmount(text)!!, 0.001)
    }

    @Test
    fun extractAmount_toleratesCommonOcrMisreadsOfTotalKeyword() {
        // "ΣΥΝΟΛΟ" read with a Latin O / digit 0 and a Μ instead of Ν
        val text = "ΚΑΦΕΣ 3,50\nΣΥΜ0Λ0 7,00"

        assertEquals(7.00, ReceiptParser.extractAmount(text)!!, 0.001)
    }

    @Test
    fun extractAmount_ignoresDatesWhenFallingBackToLargestValue() {
        val text = "ΗΜΕΡΟΜΗΝΙΑ 12.05.2026\nΚΑΦΕΣ 3,50"

        assertEquals(3.50, ReceiptParser.extractAmount(text)!!, 0.001)
    }

    @Test
    fun extractAmount_returnsNullWhenNoPriceIsPresent() {
        assertNull(ReceiptParser.extractAmount("ΕΥΧΑΡΙΣΤΟΥΜΕ ΠΟΛΥ"))
    }

    // ── Payment method ───────────────────────────────────────────────────────────

    @Test
    fun extractPaymentMethod_describesCardBrandTypeAndContactless() {
        val method = ReceiptParser.extractPaymentMethod("VISA DEBIT\nCONTACTLESS")

        assertEquals("Κάρτα Visa (χρεωστική) • ανέπαφη", method)
    }

    @Test
    fun extractPaymentMethod_detectsCash() {
        assertEquals("Μετρητά", ReceiptParser.extractPaymentMethod("ΜΕΤΡΗΤΑ 20,00"))
    }

    @Test
    fun extractPaymentMethod_returnsNullWhenUnknown() {
        assertNull(ReceiptParser.extractPaymentMethod("ΓΑΛΑ 1,20"))
    }

    // ── Transaction date ─────────────────────────────────────────────────────────

    @Test
    fun extractTransactionDate_normalizesNumericDateWithTwoDigitYear() {
        assertEquals("05/03/2026", ReceiptParser.extractTransactionDate("ΗΜ/ΝΙΑ: 5/3/26 14:02"))
    }

    @Test
    fun extractTransactionDate_rejectsImpossibleDayOrMonth() {
        assertNull(ReceiptParser.extractTransactionDate("ΚΩΔ 45/77/2026"))
    }

    @Test
    fun extractTransactionDateMillis_returnsNoonOfPurchaseDay() {
        val millis = ReceiptParser.extractTransactionDateMillis("12/06/2026")
        assertNotNull(millis)

        val cal = Calendar.getInstance().apply { timeInMillis = millis!! }
        assertEquals(2026, cal.get(Calendar.YEAR))
        assertEquals(Calendar.JUNE, cal.get(Calendar.MONTH))
        assertEquals(12, cal.get(Calendar.DAY_OF_MONTH))
        assertEquals(12, cal.get(Calendar.HOUR_OF_DAY))
    }

    // ── VAT ──────────────────────────────────────────────────────────────────────

    @Test
    fun extractVat_readsAmountFromVatLine() {
        val text = "ΚΑΘΑΡΗ ΑΞΙΑ 10,00\nΦ.Π.Α. 24% 2,40\nΣΥΝΟΛΟ 12,40"

        assertEquals(2.40, ReceiptParser.extractVat(text)!!, 0.001)
    }

    // ── Line items ───────────────────────────────────────────────────────────────

    @Test
    fun extractItems_parsesProductsAndSkipsTotalsAndPayment() {
        val text = """
            ΓΑΛΑ ΦΡΕΣΚΟ 1,80
            ΚΑΦΕ ΦΙΛΤΡΟΥ 4,20
            ΣΥΝΟΛΟ 6,00
            ΚΑΡΤΑ 6,00
        """.trimIndent()

        val items = ReceiptParser.extractItems(text, totalAmount = 6.00)

        assertEquals(listOf("Γαλα Φρεσκο", "Καφε Φιλτρου"), items.map { it.name })
        assertEquals(listOf(1.80, 4.20), items.map { it.price })
    }

    @Test
    fun extractItems_appliesQuantityFromLineAbove() {
        val text = "2 X 0,90\nΨΩΜΙ ΧΩΡΙΑΤΙΚΟ 1,80"

        val item = ReceiptParser.extractItems(text).single()

        assertEquals("Ψωμι Χωριατικο", item.name)
        assertEquals(2.0, item.quantity, 0.001)
        assertEquals(0.90, item.unitPrice, 0.001)
        assertEquals(1.80, item.price, 0.001)
    }

    // ── Serialization ────────────────────────────────────────────────────────────

    @Test
    fun serializeItems_roundTripsThroughDeserialize() {
        val items = listOf(
            ReceiptItem(name = "Γάλα", price = 3.60, quantity = 2.0, unitPrice = 1.80),
            ReceiptItem(name = "Ψωμί", price = 0.90)
        )

        val restored = ReceiptParser.deserializeItems(ReceiptParser.serializeItems(items))

        assertEquals(items, restored)
    }

    @Test
    fun serializeItems_stripsSeparatorCharactersFromNames() {
        val serialized = ReceiptParser.serializeItems(listOf(ReceiptItem("A;B|C:D", 1.0)))

        assertEquals("A B C D", ReceiptParser.deserializeItems(serialized).single().name)
    }

    @Test
    fun deserializeItems_supportsLegacyNamePriceFormat() {
        val restored = ReceiptParser.deserializeItems("Γάλα:1.8;Ψωμί:0.9")

        assertEquals(listOf(ReceiptItem("Γάλα", 1.8), ReceiptItem("Ψωμί", 0.9)), restored)
    }

    @Test
    fun deserializeItems_returnsEmptyListForBlankInput() {
        assertTrue(ReceiptParser.deserializeItems("  ").isEmpty())
    }

    // ── Store & category ─────────────────────────────────────────────────────────

    @Test
    fun extractStoreNameAndCategory_recognizeKnownBrand() {
        val text = "ΣΚΛΑΒΕΝΙΤΗΣ ΑΕ\nΑΦΜ 094000000\nΣΥΝΟΛΟ 12,40"

        assertEquals("Σκλαβενίτης", ReceiptParser.extractStoreName(text))
        assertEquals(ReceiptCategory.SUPERMARKET, ReceiptParser.extractCategory(text))
    }

    @Test
    fun extractDescription_fallsBackToCategoryPhraseForUnknownStore() {
        val description = ReceiptParser.extractDescription("ΑΓΝΩΣΤΟ", ReceiptCategory.PHARMACY, null)

        assertEquals("Αγορά από φαρμακείο", description)
    }
}
