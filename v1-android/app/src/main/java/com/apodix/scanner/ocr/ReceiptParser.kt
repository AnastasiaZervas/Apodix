package com.apodix.scanner.ocr

import com.apodix.scanner.domain.model.ReceiptCategory
import java.util.Calendar
import java.util.Locale
import java.util.regex.Pattern

data class ReceiptItem(
    val name: String,
    val price: Double,        // total line price
    val quantity: Double = 1.0,
    val unitPrice: Double = price
)

object ReceiptParser {

    private val storeMap = linkedMapOf(
        "ΣΚΛΑΒΕΝΙΤΗ" to "Σκλαβενίτης",
        "SKLAVENITIS" to "Σκλαβενίτης",
        "LIDL"        to "Lidl",
        "ΛΙΝΤΛ"       to "Lidl",
        "ΒΑΣΙΛΟΠΟΥΛΟΣ" to "ΑΒ Βασιλόπουλος",
        "AB VASIL"    to "ΑΒ Βασιλόπουλος",
        "ΑΒ ΒΑΣΙΛ"    to "ΑΒ Βασιλόπουλος",
        "ΜΑΣΟΥΤΗ"     to "Μασούτης",
        "MASOUTIS"    to "Μασούτης",
        "ΓΑΛΑΞΙΑΣ"    to "Γαλαξίας",
        "GALAXIAS"    to "Γαλαξίας",
        "MY MARKET"   to "My Market",
        "MYMARKET"    to "My Market",
        "MARKET IN"   to "Market In",
        "ΚΡΗΤΙΚΟΣ"    to "Κρητικός",
        "KRITIKOS"    to "Κρητικός",
        "BAZAAR"      to "Bazaar",
        "ΘΑΝΟΠΟΥΛΟΣ"  to "Θανόπουλος",
        "METRO CASH"  to "Metro Cash & Carry",
        "METRO"       to "Metro",

        "SHELL"       to "Shell",
        "EKO"         to "EKO",
        "ΕΚΟ"         to "EKO",
        "AVIN"        to "Avin",
        "ΑΒΙΝ"        to "Avin",
        "BP "         to "BP",
        "AEGEAN OIL"  to "Aegean Oil",
        "REVOIL"      to "Revoil",
        "ΡΕΒΟΙΛ"      to "Revoil",
        "SILK OIL"    to "Silk Oil",
        "CYCLON"      to "Cyclon",
        "ΕΛΙΝ"        to "Elin",
        "ELIN"        to "Elin",

        "COSMOTE"     to "Cosmote",
        "VODAFONE"    to "Vodafone",
        "NOVA "       to "Nova",
        "ΔΕΗ"         to "ΔΕΗ",
        "ΕΥΔΑΠ"       to "ΕΥΔΑΠ",

        "ZARA"        to "Zara",
        "H&M"         to "H&M",
        "PULL&BEAR"   to "Pull & Bear",
        "MANGO"       to "Mango",
        "ATTICA"      to "Attica",
        "BERSHKA"     to "Bershka",
        "STRADIVARIUS" to "Stradivarius",
        "JUMBO"       to "Jumbo",
        "INTERSPORT"  to "Intersport",
        "DECATHLON"   to "Decathlon",

        "PLAISI"      to "Πλαίσιο",
        "ΠΛΑΙΣΙΟ"     to "Πλαίσιο",
        "KOTSOVOLOS"  to "Κωτσόβολος",
        "ΚΩΤΣΟΒΟΛ"    to "Κωτσόβολος",
        "MEDIA MARKT" to "MediaMarkt",
        "MEDIAMARKT"  to "MediaMarkt",
        "GERMANOS"    to "Γερμανός",
        "ΓΕΡΜΑΝΟΣ"    to "Γερμανός",
        "PUBLIC"      to "Public",
        "ELECTRONET"  to "Electronet",
        "YOU.GR"      to "You.gr",

        "ΓΡΗΓΟΡΗΣ"    to "Γρηγόρης",
        "GRIGORIS"    to "Γρηγόρης",
        "EVEREST"     to "Everest",
        "ΕΒΕΡΕΣΤ"     to "Everest",
        "COFFEELAB"   to "Coffee Lab",
        "COFFEE ISLAND" to "Coffee Island",
        "COFFEE BERRY" to "Coffee Berry",
        "MIKEL"       to "Mikel",
        "ΜΙΚΕΛ"       to "Mikel",
        "STARBUCKS"   to "Starbucks",
        "GOODY'S"     to "Goody's",
        "GOODYS"      to "Goody's",
        "KFC"         to "KFC",
        "MCDONALD"    to "McDonald's",
        "ΒΕΝΕΤΗΣ"     to "Βενέτης",
        "VENETIS"     to "Βενέτης",
        "ΤΕΡΚΕΝΛΗΣ"   to "Τερκενλής"
    )

    private val amountKeywords = listOf(
        "ΣΥΝΟΛΟ", "TOTAL", "ΠΛΗΡΩΤΕΟ", "ΕΞΟΦΛΗΣΗ", "ΣΥΝΟΛΟ EUR",
        "ΣΥΝ EUR", "CASH", "ΣΥΝΟΛΙΚΟ", "ΚΑΘΑΡΟ", "ΕΞΟΦΛΗΘΗΚΕ",
        "AMOUNT", "TOTAL DUE", "GRAND TOTAL", "ΥΠΟΛΟΙΠΟ",
        "ΠΛΗΡΩΘΗΚΕ", "ΑΞΙΑ", "ΠΟΣΟ", "AMOUNT DUE"
    )

    private val decimalPattern = Pattern.compile("(\\d{1,4})\\s*[.,]\\s*(\\d{2})(?!\\d)")

    fun extractAmount(ocrText: String): Double? {
        val correctedText = preCleanText(ocrText)
        val lines = correctedText.split("\n")

        // Pass 1: lines with total keywords — collect ALL matches, take largest (grand total)
        val keywordAmounts = mutableListOf<Double>()
        for ((idx, line) in lines.withIndex()) {
            val cleanLine = removeGreekAccents(line.uppercase(Locale.getDefault()))
            if (amountKeywords.any { cleanLine.contains(removeGreekAccents(it)) }) {
                // Amount on the same line as the keyword
                val matcher = decimalPattern.matcher(line)
                var foundOnLine = false
                while (matcher.find()) {
                    val value = parseMatch(matcher) ?: continue
                    if (isValidPrice(value, line, matcher.start(), matcher.end())) {
                        keywordAmounts.add(value)
                        foundOnLine = true
                    }
                }
                // Greek receipts often print the amount on the NEXT line under "ΣΥΝΟΛΟ"
                if (!foundOnLine && idx + 1 < lines.size) {
                    val next = lines[idx + 1]
                    val m2 = decimalPattern.matcher(next)
                    while (m2.find()) {
                        val value = parseMatch(m2) ?: continue
                        if (isValidPrice(value, next, m2.start(), m2.end())) {
                            keywordAmounts.add(value)
                        }
                    }
                }
            }
        }
        if (keywordAmounts.isNotEmpty()) return keywordAmounts.max()

        // Pass 2: Fallback — the single largest decimal found anywhere (capped at 9999)
        var highest: Double? = null
        for (line in lines) {
            val matcher = decimalPattern.matcher(line)
            while (matcher.find()) {
                val value = parseMatch(matcher) ?: continue
                if (value < 9999.0 && isValidPrice(value, line, matcher.start(), matcher.end())) {
                    if (highest == null || value > highest) highest = value
                }
            }
        }
        return highest
    }

    private fun parseMatch(matcher: java.util.regex.Matcher): Double? {
        val int = matcher.group(1) ?: return null
        val dec = matcher.group(2) ?: return null
        return "$int.$dec".toDoubleOrNull()
    }

    private fun preCleanText(text: String): String = text
        .replace(Regex("(\\d)\\s*([.,])\\s*(\\d)"), "$1$2$3")
        .replace("ΣΥΝ0Λ0", "ΣΥΝΟΛΟ").replace("ΣΥΝOΛO", "ΣΥΝΟΛΟ")
        .replace("ΣYΝOΛΟ", "ΣΥΝΟΛΟ").replace("ΣYΝ0Λ0", "ΣΥΝΟΛΟ")
        // OCR very often confuses Greek capital Ν↔Μ↔Η and Ο↔0↔Α — normalize the
        // "ΣΥΝΟΛΟ/ΣΥΝΟΛΑ" family (incl. ΣΥΜΟΛΟ, ΣΥΗΟΛΟ, ΣΥΝΟΛΑ plural) to the keyword.
        .replace(Regex("ΣΥ[ΝΜΗ][ΟΑ0][ΛΔ][ΟΑ0]"), "ΣΥΝΟΛΟ")
        .replace("T0TAL", "TOTAL").replace("TOT4L", "TOTAL")
        .replace("Φ.Π.Α.", "ΦΠΑ").replace("Α.Φ.Μ.", "ΑΦΜ")

    private fun isValidPrice(value: Double, line: String, matchStart: Int, matchEnd: Int): Boolean {
        val dateRe = Regex("\\b\\d{1,2}[./-]\\d{1,2}[./-]\\d{2,4}\\b")
        if (dateRe.containsMatchIn(line)) {
            for (dm in dateRe.findAll(line)) {
                if (matchStart >= dm.range.first && matchEnd <= dm.range.last + 1) return false
            }
        }
        val upper = removeGreekAccents(line.uppercase(Locale.getDefault()))
        val noAmountKeyword = amountKeywords.none { upper.contains(removeGreekAccents(it)) }
        if (noAmountKeyword) {
            if (upper.contains("ΤΗΛ") || upper.contains("TEL") || upper.contains("PHONE") ||
                upper.contains("ΑΦΜ") || upper.contains("VAT") || upper.contains("ΓΕΜΗ") ||
                upper.contains("FAX") || upper.contains("ΤΚ") || upper.contains("ZIP")) return false
        }
        val digits = line.filter { it.isDigit() }
        if (digits.length >= 9) {
            if (digits.startsWith("210") || digits.startsWith("211") ||
                digits.startsWith("2310") || digits.startsWith("69")) return false
        }
        return true
    }

    /** Full brand match (name + category + logo domain) from the Greek brand database. */
    fun matchBrand(ocrText: String): com.apodix.scanner.domain.model.GreekBrandDatabase.BrandInfo? =
        com.apodix.scanner.domain.model.GreekBrandDatabase.match(ocrText)

    fun extractStoreName(ocrText: String): String? {
        // Prefer the comprehensive Greek brand database
        matchBrand(ocrText)?.let { return it.displayName }
        // Legacy fallback map
        val clean = removeGreekAccents(ocrText.uppercase(Locale.getDefault()))
        for ((key, value) in storeMap) {
            if (clean.contains(removeGreekAccents(key.uppercase(Locale.getDefault())))) return value
        }
        return null
    }

    /** Logo domain of the recognized brand, if any (see [GreekBrandDatabase.logoUrl]). */
    fun extractLogoDomain(ocrText: String): String? = matchBrand(ocrText)?.domain

    // Header lines that are clearly NOT the merchant name (address, tax id, contact, doc type…)
    private val headerNoise = listOf(
        "ΑΦΜ", "Α.Φ.Μ", "ΔΟΥ", "Δ.Ο.Υ", "ΤΗΛ", "TEL", "FAX", "ΓΕΜΗ", "GEMI", "ΤΚ", "Τ.Κ",
        "ΟΔΟΣ", "ΛΕΩΦ", "ΛΕΩΦΟΡΟΣ", "ΠΛΑΤΕΙΑ", "ΑΡΙΘ", "EMAIL", "E-MAIL", "WWW", "HTTP", "@",
        "ΑΠΟΔΕΙΞΗ", "ΤΙΜΟΛΟΓΙΟ", "ΛΙΑΝΙΚΗΣ", "ΠΑΡΑΣΤΑΤΙΚ", "ΣΤΟΙΧΕΙΑ", "ΦΟΡΟΛΟΓΙΚ",
        "ΗΜΕΡΟΜΗΝΙΑ", "ΩΡΑ", "ΑΡ.", "ΚΩΔΙΚΟΣ", "ΠΕΛΑΤ", "ΥΠΟΚΑΤΑΣΤΗΜΑ", "ΑΕ", "ΕΠΕ", "ΙΚΕ", "ΟΕ"
    )

    /**
     * Best-effort merchant name for stores NOT in the brand database — picks the most
     * prominent, name-like line from the top of the receipt so ANY shop shows a name
     * (not just the ~250 known brands). Returns null if nothing clean is found.
     */
    fun extractGenericMerchantName(ocrText: String): String? {
        val lines = ocrText.split("\n").map { it.trim() }.filter { it.isNotEmpty() }
        for (line in lines.take(7)) {
            val upper = removeGreekAccents(line.uppercase(Locale.getDefault()))
            if (headerNoise.any { upper.contains(removeGreekAccents(it)) }) continue
            val letters = line.count { it.isLetter() }
            val digits = line.count { it.isDigit() }
            // A store name is mostly letters, reasonably short, few digits.
            if (letters < 3 || digits > 2) continue
            if (line.length !in 3..34) continue
            if (letters.toDouble() / line.length < 0.6) continue
            return cleanItemName(line)   // reuse the title-case / trim cleaner
        }
        return null
    }

    /** Store name for DISPLAY: a recognized brand if possible, else a generic header name. */
    fun extractStoreNameOrGeneric(ocrText: String): String? =
        extractStoreName(ocrText) ?: extractGenericMerchantName(ocrText)

    /**
     * Produces a clean, grammatically-correct Greek description.
     * NEVER uses raw OCR lines (which are often garbage) — only recognized
     * store names or the category name, so the result is always proper Greek.
     */
    fun extractDescription(ocrText: String, category: ReceiptCategory, amount: Double?): String {
        val store = extractStoreName(ocrText)
        if (store != null) {
            return "${category.descriptionVerb} $store"
        }
        // No recognized store → use a clean category-based phrase (always proper Greek)
        return when (category) {
            ReceiptCategory.SUPERMARKET -> "Αγορές από σούπερ μάρκετ"
            ReceiptCategory.PHARMACY    -> "Αγορά από φαρμακείο"
            ReceiptCategory.GAS_STATION -> "Καύσιμα"
            ReceiptCategory.CAFE        -> "Καφές / Φαγητό"
            ReceiptCategory.MEDICAL     -> "Ιατρική δαπάνη"
            ReceiptCategory.REPAIRS     -> "Επισκευή / Συντήρηση"
            ReceiptCategory.BILLS       -> "Λογαριασμός"
            ReceiptCategory.CLOTHING    -> "Αγορά ρούχων"
            ReceiptCategory.ELECTRONICS -> "Αγορά ηλεκτρονικών"
            ReceiptCategory.HOME_DIY    -> "Αγορά για το σπίτι"
            ReceiptCategory.BEAUTY      -> "Προϊόντα ομορφιάς"
            ReceiptCategory.TRANSPORT   -> "Μεταφορές / Εισιτήριο"
            ReceiptCategory.PET         -> "Είδη κατοικιδίων"
            ReceiptCategory.BOOKS       -> "Βιβλία / Εκπαίδευση"
            ReceiptCategory.OPTICAL     -> "Οπτικά είδη"
            ReceiptCategory.SPORTS      -> "Αθλητικά / Γυμναστήριο"
            ReceiptCategory.AUTO        -> "Έξοδα αυτοκινήτου"
            ReceiptCategory.OTHER       -> "Απόδειξη αγοράς"
        }
    }

    fun extractCategory(ocrText: String): ReceiptCategory =
        matchBrand(ocrText)?.category ?: ReceiptCategory.classify(ocrText)

    // ── Payment method ───────────────────────────────────────────────────────────
    /** Strips Greek accents only (keeps Latin intact, unlike removeGreekAccents). */
    private fun stripGreekAccents(s: String): String = s
        .replace("Ά","Α").replace("Έ","Ε").replace("Ή","Η").replace("Ί","Ι")
        .replace("Ό","Ο").replace("Ύ","Υ").replace("Ώ","Ω").replace("Ϊ","Ι")
        .replace("Ϋ","Υ").replace("Ϊ́","Ι").replace("Ϋ́","Υ")

    fun extractPaymentMethod(ocrText: String): String? {
        // `t` keeps Latin (card brand names); `tg` strips Greek accents for Greek terms
        // like "Πιστ.Κάρτα" / "Μετρητά".
        val t = ocrText.uppercase(Locale.getDefault())
        val tg = stripGreekAccents(t)
        val contactless = t.contains("CONTACTLESS") || t.contains("ONTACTLESS") || tg.contains("ΑΝΕΠΑΦ")

        // Card type (χρεωστική / πιστωτική) from either Latin or Greek wording
        val type = when {
            t.contains("DEBIT")  || tg.contains("ΧΡΕΩΣΤ") -> "χρεωστική"
            t.contains("CREDIT") || tg.contains("ΠΙΣΤΩΤ") || tg.contains("ΠΙΣΤ.ΚΑΡΤΑ") || tg.contains("ΠΙΣΤ ΚΑΡΤΑ") -> "πιστωτική"
            else -> null
        }
        val brand = when {
            t.contains("VISA")        -> "Visa"
            t.contains("MASTERCARD") || t.contains("MASTER ") -> "Mastercard"
            t.contains("MAESTRO")     -> "Maestro"
            t.contains("AMEX") || t.contains("AMERICAN EXPRESS") -> "American Express"
            t.contains("DINERS")      -> "Diners"
            else -> null
        }
        // Any card indication (Latin brand, Greek "κάρτα", "πιστ./χρεωστ.", POS)
        val isCard = brand != null || type != null ||
            tg.contains("ΚΑΡΤΑ") || t.contains(" CARD") || t.contains("POS ") || t.contains("Π.Ο.Σ")
        if (isCard) {
            return buildString {
                append("Κάρτα")
                if (brand != null) append(" ").append(brand)
                if (type != null) append(" ($type)")
                if (contactless) append(" • ανέπαφη")
            }
        }
        if (tg.contains("ΜΕΤΡΗΤ") || t.contains("CASH")) return "Μετρητά"
        if (t.contains("PAYPAL")) return "PayPal"
        if (t.contains("IRIS") || tg.contains("ΑΜΕΣΕΣ ΠΛΗΡΩΜΕΣ")) return "IRIS"
        return null
    }

    // ── Transaction date printed on the receipt ───────────────────────────────────
    private val greekMonths = mapOf(
        "ΙΑΝ" to "Ιανουαρίου", "ΦΕΒ" to "Φεβρουαρίου", "ΜΑΡ" to "Μαρτίου",
        "ΑΠΡ" to "Απριλίου", "ΜΑΙ" to "Μαΐου", "ΙΟΥΝ" to "Ιουνίου",
        "ΙΟΥΛ" to "Ιουλίου", "ΑΥΓ" to "Αυγούστου", "ΣΕΠ" to "Σεπτεμβρίου",
        "ΟΚΤ" to "Οκτωβρίου", "ΝΟΕ" to "Νοεμβρίου", "ΔΕΚ" to "Δεκεμβρίου"
    )
    private val numericDateRe = Regex("(\\d{1,2})[./-](\\d{1,2})[./-](\\d{2,4})")
    private val monthNameDateRe = Regex("(\\d{1,2})\\s*([Α-Ω]{3,4})\\.?\\s*(\\d{4})")

    /** Returns a clean Greek date string for the purchase, or null. */
    fun extractTransactionDate(ocrText: String): String? {
        val clean = removeGreekAccents(ocrText.uppercase(Locale.getDefault()))
        monthNameDateRe.find(clean)?.let { m ->
            val day = m.groupValues[1]
            val monKey = greekMonths.keys.firstOrNull { m.groupValues[2].startsWith(it) }
            val year = m.groupValues[3]
            if (monKey != null) return "$day ${greekMonths[monKey]} $year"
        }
        numericDateRe.find(ocrText)?.let { m ->
            val d = m.groupValues[1].padStart(2, '0')
            val mo = m.groupValues[2].padStart(2, '0')
            var y = m.groupValues[3]
            if (y.length == 2) y = "20$y"
            // sanity: day 1-31, month 1-12
            if ((d.toIntOrNull() ?: 0) in 1..31 && (mo.toIntOrNull() ?: 0) in 1..12)
                return "$d/$mo/$y"
        }
        return null
    }

    /**
     * Same date detection as [extractTransactionDate], but returns the purchase date as
     * epoch millis (noon, to avoid timezone edge issues) so expenses can be grouped by the
     * REAL transaction month instead of the scan date. Returns null if no date is found.
     */
    fun extractTransactionDateMillis(ocrText: String): Long? {
        val clean = removeGreekAccents(ocrText.uppercase(Locale.getDefault()))
        monthNameDateRe.find(clean)?.let { m ->
            val day = m.groupValues[1].toIntOrNull()
            val monKey = greekMonths.keys.firstOrNull { m.groupValues[2].startsWith(it) }
            val year = m.groupValues[3].toIntOrNull()
            val monthIdx = greekMonths.keys.indexOf(monKey)
            if (day != null && monKey != null && year != null && monthIdx in 0..11) {
                return buildDateMillis(day, monthIdx, year)
            }
        }
        numericDateRe.find(ocrText)?.let { m ->
            val d = m.groupValues[1].toIntOrNull()
            val mo = m.groupValues[2].toIntOrNull()
            var y = m.groupValues[3].toIntOrNull()
            if (d != null && mo != null && y != null) {
                if (y < 100) y += 2000
                if (d in 1..31 && mo in 1..12) return buildDateMillis(d, mo - 1, y)
            }
        }
        return null
    }

    private fun buildDateMillis(day: Int, monthZeroBased: Int, year: Int): Long? = try {
        Calendar.getInstance().apply {
            clear()
            set(year, monthZeroBased, day, 12, 0, 0)
        }.timeInMillis
    } catch (e: Exception) {
        null
    }

    // ── VAT / ΦΠΑ amount ──────────────────────────────────────────────────────────
    fun extractVat(ocrText: String): Double? {
        val lines = preCleanText(ocrText).split("\n")
        for (line in lines) {
            val upper = removeGreekAccents(line.uppercase(Locale.getDefault()))
            if (upper.contains("ΦΠΑ") || upper.contains("VAT")) {
                val m = decimalPattern.matcher(line)
                var best: Double? = null
                while (m.find()) {
                    val v = parseMatch(m) ?: continue
                    // skip VAT percentage like "24%" — those are followed by %
                    if (v < 1000.0) best = if (best == null) v else maxOf(best, v)
                }
                if (best != null) return best
            }
        }
        return null
    }

    // Words that mark a line as NOT a product (totals, payment, store metadata…)
    private val nonItemKeywords = setOf(
        "ΣΥΝΟΛΟ", "TOTAL", "ΣΥΝ.", "ΥΠΟΣΥΝΟΛΟ", "ΦΠΑ", "VAT", "Φ.Π.Α",
        "ΑΛΛΑΓΗ", "CHANGE", "ΡΕΣΤΑ", "ΜΕΤΡΗΤΑ", "CASH", "ΚΑΡΤΑ", "CARD",
        "ΕΞΟΦΛΗΣΗ", "ΑΦΜ", "ΔΟΣΕΙΣ", "ΑΠΟΔΕΙΞΗ", "ΤΗΛ", "TEL", "FAX",
        "ΓΕΜΗ", "GEMI", "ΕΚΠΤΩΣΗ", "DISCOUNT", "LOYALTY", "BONUS", "ΠΟΝΤΟΙ",
        "ΕΥΧΑΡΙΣΤΟΥΜΕ", "ΔΙΕΥΘΥΝΣΗ", "ΥΠΟΛΟΙΠΟ", "ΣΥΝΑΛΛΑΓΗ", "ΠΛΗΡΩΤΕΟ",
        "ΠΛΗΡΩΜΗ", "ΕΙΔΗ", "ΤΕΜΑΧΙΑ", "ΤΕΜ.", "POS", "AUTH", "RRN", "MID",
        "TID", "ΕΓΚΡΙΣΗ", "ΑΡΙΘΜΟΣ", "ΗΜΕΡ", "ΩΡΑ", "ΧΕΙΡ", "ΤΑΜΕΙΟ",
        "MASTERCARD", "VISA", "ΦΟΡΟΛΟΓΙΚΗ", "ΣΗΜΑΝΣΗ", "ΑΞΙΑ", "ΚΑΘΑΡΗ",
        "ΕΥΡΩ", "EURO", "PURCHASE", "ΠΩΛΗΣΗ", "CONTACTLESS", "DEBIT", "CREDIT",
        // Invoice metadata (wide A4 retail invoices) that must never become "products"
        "ΔΙΑΦΟΡΑ", "ΔΙΕΥΘΥΝΣ", "ΠΕΛΑΤ", "ΠΑΡΑΣΤΑΤΙΚ", "ΠΑΡΑΛΗ", "ΠΑΡΑΔΟΣ",
        "ΣΤΟΙΧΕΙΑ", "ΠΕΡΙΟΧΗ", "ΚΩΔΙΚΟΣ", "ΓΕΝΙΚΑ ΣΥΝΟΛΑ", "ΕΠΑΓΓΕΛΜΑ", "ΔΟΥ",
        "ΠΙΣΤ.ΚΑΡΤΑ", "ΤΥΠΠΛΗΡ", "ΤΡΟΠΟΣ ΠΛΗΡ", "ΕΚΠΤΩΣΗ ΜΟΝ"
    )

    // Price at end of line, optional currency / VAT-class letter (Α,Β,Γ,Δ or *) after it
    private val itemPriceRegex =
        Regex("(\\d{1,4})[.,](\\d{2})\\s*(?:€|EUR)?\\s*[ΑΒΓΔA-D*]?\\s*$")
    // "2 X 1,50" or "2X1.50" quantity × unit-price
    private val qtyTimesRegex =
        Regex("(\\d{1,3}(?:[.,]\\d{1,3})?)\\s*[xX×]\\s*(\\d{1,4})[.,](\\d{2})")

    // A per-line VAT rate ("24,00%", "13,00%", "6,00%") marks a product row on tabular
    // A4 invoices (Πλαίσιο / Κωτσόβολος formal τιμολόγια).
    private val vatRateRegex = Regex("\\b\\d{1,2}[.,]00\\s*%")
    private val decAnywhereRegex = Regex("(\\d{1,4})[.,](\\d{2})(?!\\d)")

    fun extractItems(ocrText: String, totalAmount: Double? = null): List<ReceiptItem> {
        val cleaned = preCleanText(ocrText)
        val lines = cleaned.split("\n").map { it.trim() }

        // ── Tabular A4 invoice? Each product row carries a VAT-rate column. ──
        // The product-name column on these dense invoices usually fails OCR, so we
        // recover the reliable per-item TOTAL (last decimal on the row = value incl. VAT)
        // and label generically — far better than the garbage the till-receipt parser
        // would otherwise pick from a multi-column layout.
        if (vatRateRegex.findAll(cleaned).count() >= 2) {
            return extractInvoiceItems(lines, totalAmount)
        }

        val items = mutableListOf<ReceiptItem>()
        for ((i, line) in lines.withIndex()) {
            if (line.isEmpty()) continue
            val upper = removeGreekAccents(line.uppercase(Locale.getDefault()))
            if (nonItemKeywords.any { upper.contains(removeGreekAccents(it)) }) continue

            val priceMatch = itemPriceRegex.find(line) ?: continue
            val linePrice = "${priceMatch.groupValues[1]}.${priceMatch.groupValues[2]}".toDoubleOrNull() ?: continue
            if (linePrice <= 0.0 || linePrice >= 2000.0) continue
            // The grand-total / amount-paid line is not a product (common on POS card slips)
            if (totalAmount != null && kotlin.math.abs(linePrice - totalAmount) < 0.005) continue

            // Candidate name = everything before the price match
            var name = line.substring(0, priceMatch.range.first).trim()

            // Detect quantity × unit-price either on this line or the one above
            var quantity = 1.0
            var unitPrice = linePrice
            val qtyOnLine = qtyTimesRegex.find(line)
            val qtyAbove  = if (i > 0) qtyTimesRegex.find(lines[i - 1]) else null
            val qtyMatch  = qtyOnLine ?: qtyAbove
            if (qtyMatch != null) {
                val q = qtyMatch.groupValues[1].replace(',', '.').toDoubleOrNull()
                val u = "${qtyMatch.groupValues[2]}.${qtyMatch.groupValues[3]}".toDoubleOrNull()
                if (q != null && q > 0 && u != null && u > 0) {
                    quantity = q
                    unitPrice = u
                }
                // strip the qty expression out of the name if present on the same line
                if (qtyOnLine != null) name = name.replace(qtyOnLine.value, "").trim()
            }

            name = cleanItemName(name)
            if (isPlausibleProductName(name)) {
                items.add(ReceiptItem(name = name, price = linePrice, quantity = quantity, unitPrice = unitPrice))
            }
        }
        return items
    }

    /**
     * Item extraction for tabular A4 invoices. Each product row ends with a VAT-rate column;
     * the LAST decimal on that row is the value-incl-VAT (proven: rows sum to the grand total).
     * Product names rarely survive OCR on these dense layouts, so we fall back to "Είδος N".
     */
    private fun extractInvoiceItems(lines: List<String>, totalAmount: Double?): List<ReceiptItem> {
        val items = mutableListOf<ReceiptItem>()
        for (line in lines) {
            if (!vatRateRegex.containsMatchIn(line)) continue
            val decs = decAnywhereRegex.findAll(line).toList()
            if (decs.isEmpty()) continue
            val last = decs.last()
            val total = "${last.groupValues[1]}.${last.groupValues[2]}".toDoubleOrNull() ?: continue
            if (total <= 0.0 || total >= 5000.0) continue
            // Skip the grand-total row if it also carries a VAT rate
            if (totalAmount != null && kotlin.math.abs(total - totalAmount) < 0.005) continue

            val firstDigit = line.indexOfFirst { it.isDigit() }
            val rawName = if (firstDigit > 0) line.substring(0, firstDigit) else ""
            var name = cleanItemName(rawName)
            if (!isPlausibleProductName(name)) name = "Είδος ${items.size + 1}"
            items.add(ReceiptItem(name = name, price = total, quantity = 1.0, unitPrice = total))
        }
        return items
    }

    private fun cleanItemName(raw: String): String {
        var s = raw
        // strip leading product codes / barcodes / VAT marks
        s = s.replace(Regex("^[\\d\\s*#.\\-/]+"), "")
        // strip trailing weight/qty leftovers like "0,540 ΚΓ" or "720ΓΡ"
        s = s.replace(Regex("\\s+\\d+([.,]\\d+)?\\s*(ΚΓ|KG|ΓΡ|GR|ML|ΜΛ|LT|ΛΙΤ|L)\\.?$", RegexOption.IGNORE_CASE), "")
        // collapse whitespace, trim stray punctuation
        s = s.replace(Regex("\\s{2,}"), " ").trim().trim('-', '.', '*', ',', ':')
        // Title-case for a premium look (ΓΑΛΑ ΦΡΕΣΚΟ → Γαλα Φρεσκο)
        return s.split(" ").joinToString(" ") { w ->
            if (w.length > 1) w[0].uppercase() + w.substring(1).lowercase() else w
        }.trim()
    }

    private fun isPlausibleProductName(name: String): Boolean {
        if (name.length < 3) return false
        val letters = name.count { it.isLetter() }
        if (letters < 3) return false
        // reject lines that are mostly digits/symbols (OCR noise)
        return letters.toDouble() / name.length >= 0.5
    }

    fun serializeItems(items: List<ReceiptItem>): String =
        items.joinToString(";") {
            val n = it.name.replace(":", " ").replace(";", " ").replace("|", " ")
            "$n|${it.price}|${it.quantity}|${it.unitPrice}"
        }

    fun deserializeItems(serialized: String): List<ReceiptItem> {
        if (serialized.isBlank()) return emptyList()
        return serialized.split(";").mapNotNull { entry ->
            // New format: name|price|qty|unit  — fall back to legacy "name:price"
            if (entry.contains("|")) {
                val p = entry.split("|")
                if (p.size >= 2) {
                    ReceiptItem(
                        name = p[0],
                        price = p[1].toDoubleOrNull() ?: 0.0,
                        quantity = p.getOrNull(2)?.toDoubleOrNull() ?: 1.0,
                        unitPrice = p.getOrNull(3)?.toDoubleOrNull() ?: (p[1].toDoubleOrNull() ?: 0.0)
                    )
                } else null
            } else {
                val p = entry.split(":")
                if (p.size == 2) ReceiptItem(p[0], p[1].toDoubleOrNull() ?: 0.0) else null
            }
        }
    }

    fun removeGreekAccents(text: String): String = text
        .uppercase(Locale.getDefault())
        .replace("Ά", "Α").replace("Έ", "Ε").replace("Ή", "Η")
        .replace("Ί", "Ι").replace("Ό", "Ο").replace("Ύ", "Υ")
        .replace("Ώ", "Ω").replace("Ϊ", "Ι").replace("Ϋ", "Υ")
        // Latin look-alikes → Greek for matching
        .replace("A", "Α").replace("B", "Β").replace("E", "Ε")
        .replace("H", "Η").replace("I", "Ι").replace("K", "Κ")
        .replace("M", "Μ").replace("N", "Ν").replace("O", "Ο")
        .replace("P", "Ρ").replace("T", "Τ").replace("X", "Χ")
        .replace("Y", "Υ")
}
