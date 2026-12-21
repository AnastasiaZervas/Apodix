package com.apodix.scanner.domain.model

import com.apodix.scanner.theme.*
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.*
import java.util.Locale

enum class ReceiptCategory(
    val id: String,
    val displayName: String,
    val icon: ImageVector,
    val color: Color,
    val keywords: List<String>,
    val descriptionVerb: String
) {
    SUPERMARKET(
        "supermarket",
        "Σούπερ Μάρκετ",
        Icons.Rounded.ShoppingCart,
        CatSupermarket,
        listOf("ΑΒ", "ΣΚΛΑΒΕΝΙΤΗΣ", "SKLAVENITIS", "ΛΙΝΤΛ", "LIDL", "ΜΑΣΟΥΤΗΣ", "METRO", "ΓΑΛΑΞΙΑΣ", "MY MARKET", "MYMARKET", "ΚΡΗΤΙΚΟΣ", "ΣΚΛΑΒ", "SUPER MARKET", "ΣΟΥΠΕΡ ΜΑΡΚΕΤ", "BAZAAR", "DISCOUNT"),
        "Αγορές από"
    ),
    PHARMACY(
        "pharmacy",
        "Φαρμακείο",
        Icons.Rounded.LocalPharmacy,
        CatPharmacy,
        listOf("ΦΑΡΜΑΚ", "PHARMAC", "DRUGS", "APOTHEKE"),
        "Φάρμακα από"
    ),
    GAS_STATION(
        "gas",
        "Βενζινάδικο",
        Icons.Rounded.LocalGasStation,
        CatGas,
        listOf("ΒΕΝΖΙΝΗ", "SHELL", "BP", "EKO", "AEGEAN", "ΕΚΟ", "REPSOL", "ΚΑΥΣΙΜΑ", "GAS", "PETROL", "DIESEL", "ΚΑΥΣΙΜΩΝ", "ΕΛΙΝ", "AVIN", "REVOIL", "CYCLON", "SILK OIL"),
        "Καύσιμα"
    ),
    CAFE(
        "cafe",
        "Καφέ / Εστιατόριο",
        Icons.Rounded.LocalCafe,
        CatCafe,
        listOf("ΚΑΦΕ", "ΕΣΤΙΑΤΟΡΙΟ", "COFFEE", "CAFE", "CAFETERIA", "ΜΠΑΡ", "BAR", "ΤΑΒΕΡΝΑ", "PIZZA", "ΠΙΤΣΑ", "BURGERS", "ΦΑΓΗΤΟ", "TAVERN", "RESTAURANT", "ΨΗΣΤΑΡΙΑ", "ΓΥΡΑΔΙΚΟ", "EVEREST", "ΓΡΗΓΟΡΗΣ", "MIKEL", "STARBUCKS"),
        "Φαγητό / Καφές από"
    ),
    MEDICAL(
        "medical",
        "Ιατρείο / Υγεία",
        Icons.Rounded.LocalHospital,
        CatMedical,
        listOf("ΙΑΤΡΕΙΟ", "ΚΛΙΝΙΚΗ", "ΔΙΑΓΝΩΣΤΙΚΟ", "MEDICINE", "HEALTH", "ΔΙΑΓΝΩΣΤΙΚΑ", "ΓΙΑΤΡΟΣ", "ΟΔΟΝΤΙΑΤΡΟΣ", "DOCTOR", "CLINIC", "ΥΓΕΙΑ", "ΝΟΣΟΚΟΜΕΙΟ", "THERAPY"),
        "Ιατρική επίσκεψη"
    ),
    REPAIRS(
        "repairs",
        "Επισκευές",
        Icons.Rounded.Build,
        CatRepairs,
        listOf("ΣΥΝΕΡΓΕΙΟ", "ΚΤΕΟ", "SERVICE", "ΕΠΙΣΚΕΥΗ", "ΜΗΧΑΝΙΚΟΣ", "WRENCH", "GARAGE", "ΑΝΤΑΛΛΑΚΤΙΚΑ", "SPARE PARTS", "CAR REPAIR", "ΛΑΣΤΙΧΑ", "TIRES"),
        "Επισκευή από"
    ),
    BILLS(
        "bills",
        "Λογαριασμοί",
        Icons.Rounded.Receipt,
        CatBills,
        listOf("ΔΕΗ", "ΕΥΔΑΠ", "COSMOTE", "VODAFONE", "NOVA", "ΔΕΔΔΗΕ", "ΗΛΕΚΤΡΙΣΜΟΣ", "ΛΟΓΑΡΙΑΣΜΟΣ", "ΤΗΛΕΦΩΝΟ", "INTERNET", "WIND", "ΕΛΤΑ", "COURIER", "TAXISNET", "ΕΦΟΡΙΑ"),
        "Λογαριασμός"
    ),
    CLOTHING(
        "clothing",
        "Ρούχα",
        Icons.Rounded.Checkroom,
        CatClothing,
        listOf("ΡΟΥΧΑ", "ΕΝΔΥΜΑΤΑ", "SHIRT", "ZARA", "H&M", "PULL&BEAR", "MANGO", "ATTICA", "ΥΠΟΔΗΜΑΤΑ", "ΠΑΠΟΥΤΣΙΑ", "CLOTHES", "FASHION", "WEAR", "SHOES", "BERSHKA", "STRADIVARIUS", "INTERSPORT", "DECATHLON"),
        "Ρούχα / Αξεσουάρ από"
    ),
    ELECTRONICS(
        "electronics",
        "Ηλεκτρονικά",
        Icons.Rounded.Devices,
        CatElectronics,
        listOf(
            "ΠΛΑΙΣΙΟ", "PLAISIO", "PLAISI", "COMPUTERS",
            "ΚΩΤΣΟΒΟΛΟΣ", "KOTSOVOLOS", "ΚΩΤΣΟΒΟΛ",
            "PUBLIC", "MEDIA MARKT", "MEDIAMARKT",
            "ΓΕΡΜΑΝΟΣ", "GERMANOS", "ELECTRONET", "EXPERT",
            "MULTIRAMA", "SKROUTZ", "ΛΕΥΚΕΣ ΣΥΣΚΕΥΕΣ"
        ),
        "Ηλεκτρονικά από"
    ),
    HOME_DIY(
        "home_diy",
        "Σπίτι & DIY",
        Icons.Rounded.Home,
        CatHomeDiy,
        listOf(
            "IKEA", "ΙΚΕΑ", "LEROY MERLIN", "LEROYMERLIN", "ΛΕΡΟΥΑ",
            "PRAKTIKER", "JYSK", "JUMBO", "FOURLIS",
            "ΚΑΤΟΙΚΙΑ", "ΕΠΙΠΛΑ", "MOBILIER", "ΟΙΚΙΑΚΑ"
        ),
        "Αγορά για το σπίτι από"
    ),
    BEAUTY(
        "beauty",
        "Ομορφιά",
        Icons.Rounded.Face,
        CatBeauty,
        listOf(
            "HONDOS", "ΧΟΝΤΟΣ", "DOUGLAS", "NOTINO", "SEPHORA",
            "ΚΟΜΜΩΤΗΡΙΟ", "ΚΟΜΜΩΤΗ", "BARBERSHOP", "NAIL",
            "ΑΙΣΘΗΤΙΚΗ", "BEAUTICIAN", "BEAUTY", "COSMETICS",
            "ΚΑΛΛΥΝΤΙΚ", "PARFUM", "ΑΡΩΜΑΤ"
        ),
        "Ομορφιά από"
    ),
    TRANSPORT(
        "transport",
        "Μεταφορές",
        Icons.Rounded.DirectionsBus,
        CatTransport,
        listOf(
            "AEGEAN", "OLYMPIC AIR", "OLYMPICAIR", "SKY EXPRESS",
            "RYANAIR", "WIZZ AIR", "EASYJET", "VOLOTEA",
            "HELLENIC TRAIN", "ΤΡΑΙΝΟΣΕ", "TRAINOSE",
            "ΚΤΕΛ", "ΟΑΣΑ", "ΗΣΑΠ", "ΑΤΤΙΚΟ ΜΕΤΡΟ", "METRO TICKET",
            "BLUE STAR", "BLUESTAR", "ANEK", "MINOAN", "ATTICA FERRIES",
            "SUPERFAST", "SEAJET", "HELLENIC SEAWAYS",
            "UBER", "TAXIBEAT", "INDRIVER", "BEAT TAXI",
            "PARKING", "ΑΤΤΙΚΗ ΟΔΟΣ", "ΕΓΝΑΤΙΑ", "ΕΟΔΕ"
        ),
        "Μεταφορά από"
    ),
    PET(
        "pet",
        "Κατοικίδια",
        Icons.Rounded.Pets,
        CatPet,
        listOf(
            "PETCITY", "PET CITY", "DOCTOR PET", "DOCTORPET",
            "PETSHOP", "PET SHOP", "ZOOPLUS",
            "ΚΤΗΝΙΑΤΡ", "VETERINAR", "ΚΤΗΝΙΑΤΡΕΙΟ",
            "ΖΩΟΤΡΟΦ", "PETFOOD", "PET FOOD"
        ),
        "Κτηνιατρείο / Pet από"
    ),
    BOOKS(
        "books",
        "Βιβλία & Εκπαίδευση",
        Icons.Rounded.MenuBook,
        CatBooks,
        listOf(
            "ΕΛΕΥΘΕΡΟΥΔΑΚ", "BOOKS.GR", "ΠΟΛΙΤΕΙΑ", "POLITEIA",
            "ΙΑΝΟΣ", "IANOS", "GUTENBERG", "ΨΥΧΟΓΙΟΣ", "PSICHOGIOS",
            "ΜΕΤΑΙΧΜΙΟ", "ΕΥΡΥΠΙΔΗΣ", "EVRIPIDIS",
            "ΒΙΒΛΙΟΠΩΛ", "BOOKSTORE", "ΧΑΡΤΟΠΩΛ", "PAPER PACK",
            "ΦΡΟΝΤΙΣΤΗΡ", "TUTORING", "ΕΚΠΑΙΔΕΥΤ"
        ),
        "Αγορά βιβλίου από"
    ),
    OPTICAL(
        "optical",
        "Οπτικά",
        Icons.Rounded.Visibility,
        CatOptical,
        listOf(
            "ΟΠΤΙΚ", "OPTIC", "ΟΦΘΑΛΜ", "OPHTALM",
            "SYNOPTICA", "ΣΥΝΟΠΤΙΚ", "GRAND OPTICAL", "GRANDOPTICAL",
            "FIELMANN", "ALAIN AFFLELOU", "LENS",
            "ΓΥΑΛΙΑ ΟΡΑΣΕΩΣ", "ΦΑΚΟΙ ΕΠΑΦΗΣ"
        ),
        "Οπτικά από"
    ),
    SPORTS(
        "sports",
        "Αθλητισμός",
        Icons.Rounded.FitnessCenter,
        CatSports,
        listOf(
            "INTERSPORT", "DECATHLON", "FOOT LOCKER", "FOOTLOCKER",
            "SPORT", "GYM", "FITNESS", "ΓΥΜΝΑΣΤΗΡ",
            "HOLMES PLACE", "HOLMESPLACE", "VIVERE", "MCFIT",
            "ANYTIME FITNESS", "ΑΘΛΗΤΙΚ", "ATHLETIC"
        ),
        "Αθλητισμός / Γυμναστήριο"
    ),
    AUTO(
        "auto",
        "Αυτοκίνητο",
        Icons.Rounded.DirectionsCar,
        CatAuto,
        listOf(
            "SPEEDY", "MIDAS", "EUROMASTER", "ΕΛΑΣΤΙΚ", "TIRES",
            "ΑΝΤΑΛΛΑΚΤΙΚ", "SPARE PARTS", "BOSCH SERVICE",
            "ΣΥΝΕΡΓΕΙΟ ΑΥΤΟΚ", "CAR SERVICE", "AUTO PARTS",
            "ΛΙΠΑΝΤ", "ΛΑΔΙΑ", "ΜΠΑΤΑΡΙ", "BATTERY"
        ),
        "Αυτοκίνητο από"
    ),
    OTHER(
        "other",
        "Άλλο",
        Icons.Rounded.Category,
        CatOther,
        emptyList(),
        "Απόδειξη από"
    );

    companion object {
        fun classify(ocrText: String): ReceiptCategory {
            // Normalize once: uppercase, strip accents, fold Latin look-alikes to Greek
            val cleanText = normalize(ocrText)

            // Priority order: more specific categories first to avoid generic false matches
            val priority = listOf(
                PHARMACY, GAS_STATION, MEDICAL, ELECTRONICS, OPTICAL, PET,
                TRANSPORT, SPORTS, BEAUTY, BOOKS, AUTO, BILLS, HOME_DIY,
                CAFE, CLOTHING, REPAIRS, SUPERMARKET
            )
            for (category in priority) {
                for (keyword in category.keywords) {
                    val cleanKeyword = normalize(keyword)
                    if (matchesKeyword(cleanText, cleanKeyword)) {
                        android.util.Log.d("ApodixOCR", "Category=${category.displayName} matched keyword='$keyword'")
                        return category
                    }
                }
            }
            android.util.Log.d("ApodixOCR", "Category=Άλλο (no keyword matched)")
            return OTHER
        }

        /**
         * Hybrid matching:
         * - Long keywords (≥5 chars) are specific enough → substring match
         *   (so roots like "ΦΑΡΜΑΚ" catch "ΦΑΡΜΑΚΕΙΟ"/"ΦΑΡΜΑΚΕΙΑ" and OCR joins).
         * - Short keywords (ΑΒ, BP, EKO) → whole-word only, to avoid false
         *   positives inside unrelated tokens like a hash "1ABBIES".
         */
        private fun matchesKeyword(haystack: String, needle: String): Boolean {
            if (needle.length < 2) return false
            if (needle.length >= 5) return haystack.contains(needle)
            var from = 0
            while (true) {
                val idx = haystack.indexOf(needle, from)
                if (idx < 0) return false
                val before = if (idx > 0) haystack[idx - 1] else ' '
                val after = if (idx + needle.length < haystack.length) haystack[idx + needle.length] else ' '
                if (!Character.isLetterOrDigit(before) && !Character.isLetterOrDigit(after)) return true
                from = idx + 1
            }
        }

        /**
         * Uppercase + strip Greek accents + fold Latin look-alike letters to Greek,
         * so OCR that misreads "ΦΑΡΜΑΚΕΙΟ" as "ΦAPMAKEIO" still matches.
         */
        private fun normalize(text: String): String = text
            .uppercase(Locale.getDefault())
            .replace("Ά", "Α").replace("Έ", "Ε").replace("Ή", "Η")
            .replace("Ί", "Ι").replace("Ό", "Ο").replace("Ύ", "Υ")
            .replace("Ώ", "Ω").replace("Ϊ", "Ι").replace("Ϋ", "Υ")
            .replace("A", "Α").replace("B", "Β").replace("E", "Ε")
            .replace("H", "Η").replace("I", "Ι").replace("K", "Κ")
            .replace("M", "Μ").replace("N", "Ν").replace("O", "Ο")
            .replace("P", "Ρ").replace("T", "Τ").replace("X", "Χ")
            .replace("Y", "Υ").replace("Z", "Ζ")

        fun fromId(id: String): ReceiptCategory {
            return entries.find { it.id == id } ?: OTHER
        }
    }
}
