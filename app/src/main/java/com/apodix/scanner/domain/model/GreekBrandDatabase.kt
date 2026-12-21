package com.apodix.scanner.domain.model

import java.util.Locale

/**
 * Comprehensive Greek market brand database.
 * Maps normalized OCR keywords → BrandInfo (display name, category, logo domain).
 * Covers all major sectors of the Greek retail market (~400+ entries).
 *
 * Matching: keywords ≥5 chars use substring match (catches OCR joins/roots).
 *           keywords <5 chars use word-boundary match (avoids false positives).
 *
 * The domain resolves a bundled logo ([BrandLogos]) or, as a fallback, an online favicon ([logoUrl]).
 */
object GreekBrandDatabase {

    data class BrandInfo(
        val displayName: String,
        val category: ReceiptCategory,
        val domain: String? = null
    )

    // Entries: key = uppercase, no accents, Latin look-alikes folded to Greek
    // Sorted longest-first so more specific names match before generic roots.
    private val raw: List<Pair<String, BrandInfo>> = listOf(

        // ── SUPERMARKETS ──────────────────────────────────────────────────────────
        "ΣΚΛΑΒΕΝΙΤΗΣ"    to BrandInfo("Σκλαβενίτης",     ReceiptCategory.SUPERMARKET, "sklavenitis.gr"),
        "SKLAVENITIS"    to BrandInfo("Σκλαβενίτης",     ReceiptCategory.SUPERMARKET, "sklavenitis.gr"),
        "ΣΚΛΑΒ"          to BrandInfo("Σκλαβενίτης",     ReceiptCategory.SUPERMARKET, "sklavenitis.gr"),
        "AB VASIL"       to BrandInfo("ΑΒ Βασιλόπουλος", ReceiptCategory.SUPERMARKET, "ab.gr"),
        "ΒΑΣΙΛΟΠΟΥΛΟΣ"   to BrandInfo("ΑΒ Βασιλόπουλος", ReceiptCategory.SUPERMARKET, "ab.gr"),
        "ΒΑΣΙΛΟΠ"        to BrandInfo("ΑΒ Βασιλόπουλος", ReceiptCategory.SUPERMARKET, "ab.gr"),
        "MASOUTIS"       to BrandInfo("Μασούτης",         ReceiptCategory.SUPERMARKET, "masoutis.gr"),
        "ΜΑΣΟΥΤΗ"        to BrandInfo("Μασούτης",         ReceiptCategory.SUPERMARKET, "masoutis.gr"),
        "MY MARKET"      to BrandInfo("My Market",        ReceiptCategory.SUPERMARKET, "mymarket.gr"),
        "MYMARKET"       to BrandInfo("My Market",        ReceiptCategory.SUPERMARKET, "mymarket.gr"),
        "MARKET IN"      to BrandInfo("Market In",        ReceiptCategory.SUPERMARKET, "marketin.gr"),
        "MARKETIN"       to BrandInfo("Market In",        ReceiptCategory.SUPERMARKET, "marketin.gr"),
        "GALAXIAS"       to BrandInfo("Γαλαξίας",         ReceiptCategory.SUPERMARKET),
        "ΓΑΛΑΞΙΑΣ"       to BrandInfo("Γαλαξίας",         ReceiptCategory.SUPERMARKET),
        "KRITIKOS"       to BrandInfo("Κρητικός",         ReceiptCategory.SUPERMARKET, "kritikos.gr"),
        "ΚΡΗΤΙΚΟΣ"       to BrandInfo("Κρητικός",         ReceiptCategory.SUPERMARKET, "kritikos.gr"),
        "ΚΡΗΤΙΚ"         to BrandInfo("Κρητικός",         ReceiptCategory.SUPERMARKET, "kritikos.gr"),
        "BAZAAR"         to BrandInfo("Bazaar",            ReceiptCategory.SUPERMARKET),
        "ΘΑΝΟΠΟΥΛΟΣ"     to BrandInfo("Θανόπουλος",       ReceiptCategory.SUPERMARKET, "thanopoulοs.gr"),
        "THANOPOUL"      to BrandInfo("Θανόπουλος",       ReceiptCategory.SUPERMARKET),
        "METRO CASH"     to BrandInfo("Metro Cash & Carry",ReceiptCategory.SUPERMARKET, "metro.gr"),
        "ΣΠΑΡ"           to BrandInfo("Spar",              ReceiptCategory.SUPERMARKET, "spar.com"),
        "ΗΛΙΟΠΟΥΛΟΣ"     to BrandInfo("Ηλιόπουλος",       ReceiptCategory.SUPERMARKET),
        "ΧΑΛΚΙΑΔΑΚΗΣ"    to BrandInfo("Χαλκιαδάκης",      ReceiptCategory.SUPERMARKET),
        "ΒΕΡΟΠΟΥΛΟΣ"     to BrandInfo("Βεροπούλος",        ReceiptCategory.SUPERMARKET),
        "VEROPOULOS"     to BrandInfo("Βεροπούλος",        ReceiptCategory.SUPERMARKET),
        "DISCOUNT MARKT" to BrandInfo("Discount Markt",   ReceiptCategory.SUPERMARKET),
        "DISCOUNT MARK"  to BrandInfo("Discount Markt",   ReceiptCategory.SUPERMARKET),
        "ΓΑΛΑΚΤΟΠΩΛ"     to BrandInfo("Γαλακτοπωλείο",    ReceiptCategory.SUPERMARKET),
        "ΛΑΪΚΗ ΑΓΟΡΑ"    to BrandInfo("Λαϊκή Αγορά",      ReceiptCategory.SUPERMARKET),
        "CASH AND CARRY" to BrandInfo("Cash & Carry",     ReceiptCategory.SUPERMARKET),
        "ΜΙΝΙΜΑΡΚΕΤ"     to BrandInfo("Μίνι Μάρκετ",      ReceiptCategory.SUPERMARKET),
        "MINIMARKET"     to BrandInfo("Μίνι Μάρκετ",      ReceiptCategory.SUPERMARKET),
        "SUPER MARKET"   to BrandInfo("Σούπερ Μάρκετ",    ReceiptCategory.SUPERMARKET),
        "SUPERMARKET"    to BrandInfo("Σούπερ Μάρκετ",    ReceiptCategory.SUPERMARKET),
        "ΣΟΥΠΕΡ ΜΑΡΚ"    to BrandInfo("Σούπερ Μάρκετ",    ReceiptCategory.SUPERMARKET),
        "ΛΙΝΤΛ"          to BrandInfo("Lidl",              ReceiptCategory.SUPERMARKET, "lidl.gr"),
        "LIDL"           to BrandInfo("Lidl",              ReceiptCategory.SUPERMARKET, "lidl.gr"),
        "ΣΚΛΑΒ"          to BrandInfo("Σκλαβενίτης",       ReceiptCategory.SUPERMARKET, "sklavenitis.gr"),
        "ΧΡΗΣΤΟΣ ΚΟΛΕΤΣ" to BrandInfo("Κολέτσης",         ReceiptCategory.SUPERMARKET),
        "ΝΤΙΣΚΑΟΥΝΤ"     to BrandInfo("Discount",          ReceiptCategory.SUPERMARKET),
        "ΠΡΑΤΗΡΙΟ ΤΡΟΦ"  to BrandInfo("Πρατήριο Τροφίμων",ReceiptCategory.SUPERMARKET),

        // ── GAS STATIONS ──────────────────────────────────────────────────────────
        "SHELL"          to BrandInfo("Shell",             ReceiptCategory.GAS_STATION, "shell.com"),
        "AEGEAN OIL"     to BrandInfo("Aegean Oil",        ReceiptCategory.GAS_STATION, "aegeanoil.gr"),
        "AEGEANOIL"      to BrandInfo("Aegean Oil",        ReceiptCategory.GAS_STATION, "aegeanoil.gr"),
        "MOTOR OIL"      to BrandInfo("Motor Oil",         ReceiptCategory.GAS_STATION, "motoroil.gr"),
        "REPSOL"         to BrandInfo("Repsol",            ReceiptCategory.GAS_STATION, "repsol.com"),
        "REVOIL"         to BrandInfo("Revoil",            ReceiptCategory.GAS_STATION, "revoil.gr"),
        "ΡΕΒΟΙΛ"         to BrandInfo("Revoil",            ReceiptCategory.GAS_STATION, "revoil.gr"),
        "SILK OIL"       to BrandInfo("Silk Oil",          ReceiptCategory.GAS_STATION, "silkoil.gr"),
        "SILKOIL"        to BrandInfo("Silk Oil",          ReceiptCategory.GAS_STATION, "silkoil.gr"),
        "CYCLON"         to BrandInfo("Cyclon",            ReceiptCategory.GAS_STATION, "cyclon.gr"),
        "MAMIDOIL"       to BrandInfo("Mamidoil",          ReceiptCategory.GAS_STATION),
        "JETOIL"         to BrandInfo("Jet Oil",           ReceiptCategory.GAS_STATION),
        "CORAL"          to BrandInfo("Coral / TotalEnergies", ReceiptCategory.GAS_STATION),
        "TOTAL ENERG"    to BrandInfo("TotalEnergies",     ReceiptCategory.GAS_STATION, "totalenergies.com"),
        "ΕΛΙΝ"           to BrandInfo("Elin",              ReceiptCategory.GAS_STATION, "elin.gr"),
        "AVIN"           to BrandInfo("Avin",              ReceiptCategory.GAS_STATION, "avin.gr"),
        "ΑΒΙΝ"           to BrandInfo("Avin",              ReceiptCategory.GAS_STATION, "avin.gr"),
        "NAFTA"          to BrandInfo("Nafta",             ReceiptCategory.GAS_STATION),
        "ΝΑΦΤΑ"          to BrandInfo("Nafta",             ReceiptCategory.GAS_STATION),
        "ΠΡΑΤΗΡΙΟ ΚΑΥΣ"  to BrandInfo("Πρατήριο Καυσίμων",ReceiptCategory.GAS_STATION),
        "ΒΕΝΖΙΝΑΔΙΚΟ"    to BrandInfo("Βενζινάδικο",       ReceiptCategory.GAS_STATION),

        // ── ELECTRONICS ───────────────────────────────────────────────────────────
        "ΠΛΑΙΣΙΟ"        to BrandInfo("Πλαίσιο",          ReceiptCategory.ELECTRONICS, "plaisio.gr"),
        "PLAISIO"        to BrandInfo("Πλαίσιο",          ReceiptCategory.ELECTRONICS, "plaisio.gr"),
        "PLAISI"         to BrandInfo("Πλαίσιο",          ReceiptCategory.ELECTRONICS, "plaisio.gr"),
        "ΚΩΤΣΟΒΟΛΟΣ"     to BrandInfo("Κωτσόβολος",       ReceiptCategory.ELECTRONICS, "kotsovolos.gr"),
        "KOTSOVOLOS"     to BrandInfo("Κωτσόβολος",       ReceiptCategory.ELECTRONICS, "kotsovolos.gr"),
        "ΚΩΤΣΟΒΟΛ"       to BrandInfo("Κωτσόβολος",       ReceiptCategory.ELECTRONICS, "kotsovolos.gr"),
        "NEXT GEN RETAIL" to BrandInfo("Κωτσόβολος",      ReceiptCategory.ELECTRONICS, "kotsovolos.gr"), // legal entity on receipts
        "NEXTGEN RETAIL" to BrandInfo("Κωτσόβολος",       ReceiptCategory.ELECTRONICS, "kotsovolos.gr"),
        "NEXT GEN"       to BrandInfo("Κωτσόβολος",       ReceiptCategory.ELECTRONICS, "kotsovolos.gr"), // robust to OCR cutting "RETAIL"
        "MEDIA MARKT"    to BrandInfo("MediaMarkt",        ReceiptCategory.ELECTRONICS, "mediamarkt.gr"),
        "MEDIAMARKT"     to BrandInfo("MediaMarkt",        ReceiptCategory.ELECTRONICS, "mediamarkt.gr"),
        "GERMANOS"       to BrandInfo("Γερμανός",          ReceiptCategory.ELECTRONICS, "germanos.gr"),
        "ΓΕΡΜΑΝΟΣ"       to BrandInfo("Γερμανός",          ReceiptCategory.ELECTRONICS, "germanos.gr"),
        "EXPERT"         to BrandInfo("Expert",            ReceiptCategory.ELECTRONICS, "expert.gr"),
        "ELECTRONET"     to BrandInfo("Electronet",        ReceiptCategory.ELECTRONICS),
        "MULTIRAMA"      to BrandInfo("Multirama",         ReceiptCategory.ELECTRONICS, "multirama.gr"),
        "ELECTROSMART"   to BrandInfo("Electrosmart",      ReceiptCategory.ELECTRONICS),
        "ISTORM"         to BrandInfo("iStorm",            ReceiptCategory.ELECTRONICS, "istorm.gr"),
        "IPLUS"          to BrandInfo("iPlus",             ReceiptCategory.ELECTRONICS),
        "MACGURU"        to BrandInfo("MacGuru",           ReceiptCategory.ELECTRONICS),
        "DATASHOP"       to BrandInfo("Datashop",          ReceiptCategory.ELECTRONICS),
        "SKROUTZ"        to BrandInfo("Skroutz",           ReceiptCategory.ELECTRONICS, "skroutz.gr"),
        "YOU.GR"         to BrandInfo("You.gr",            ReceiptCategory.ELECTRONICS, "you.gr"),
        "APPLE STORE"    to BrandInfo("Apple Store",       ReceiptCategory.ELECTRONICS, "apple.com"),
        "SAMSUNG"        to BrandInfo("Samsung",           ReceiptCategory.ELECTRONICS, "samsung.com"),
        "ΦΩΤΕΙΝΟΣ"       to BrandInfo("Φωτεινός",          ReceiptCategory.ELECTRONICS),
        "ΣΥΝΕΡΓ ΚΙΝΗΤ"   to BrandInfo("Συνεργείο Κινητών",ReceiptCategory.ELECTRONICS),

        // ── PHARMACY ──────────────────────────────────────────────────────────────
        "ΦΑΡΜΑΚΕΙΟ"      to BrandInfo("Φαρμακείο",        ReceiptCategory.PHARMACY),
        "FARMAKEIO"      to BrandInfo("Φαρμακείο",        ReceiptCategory.PHARMACY),
        "ΒΕΡΓΙΝΑ ΦΑΡΜ"   to BrandInfo("Βεργίνα Φάρμα",   ReceiptCategory.PHARMACY),
        "ΦΑΡΜ ΕΛΛΑΔΟΣ"   to BrandInfo("Φαρμακεία Ελλάδος",ReceiptCategory.PHARMACY),
        "PHARMACY"       to BrandInfo("Φαρμακείο",        ReceiptCategory.PHARMACY),
        "APOTHEKE"       to BrandInfo("Φαρμακείο",        ReceiptCategory.PHARMACY),

        // ── CAFES / RESTAURANTS ───────────────────────────────────────────────────
        "ΓΡΗΓΟΡΗΣ"       to BrandInfo("Γρηγόρης",         ReceiptCategory.CAFE, "grigoris.gr"),
        "GRIGORIS"       to BrandInfo("Γρηγόρης",         ReceiptCategory.CAFE, "grigoris.gr"),
        "EVEREST"        to BrandInfo("Everest",           ReceiptCategory.CAFE, "everest.gr"),
        "ΕΒΕΡΕΣΤ"        to BrandInfo("Everest",           ReceiptCategory.CAFE, "everest.gr"),
        "MIKEL"          to BrandInfo("Mikel",             ReceiptCategory.CAFE, "mikel.gr"),
        "ΜΙΚΕΛ"          to BrandInfo("Mikel",             ReceiptCategory.CAFE, "mikel.gr"),
        "STARBUCKS"      to BrandInfo("Starbucks",         ReceiptCategory.CAFE, "starbucks.com"),
        "COFFEE ISLAND"  to BrandInfo("Coffee Island",     ReceiptCategory.CAFE, "coffeeisland.gr"),
        "COFFEEISLAND"   to BrandInfo("Coffee Island",     ReceiptCategory.CAFE, "coffeeisland.gr"),
        "COFFEE BERRY"   to BrandInfo("Coffee Berry",      ReceiptCategory.CAFE, "coffeeberry.gr"),
        "COFFEEBERRY"    to BrandInfo("Coffee Berry",      ReceiptCategory.CAFE, "coffeeberry.gr"),
        "COFFEELAB"      to BrandInfo("The Coffee Lab",    ReceiptCategory.CAFE),
        "COFFEE LAB"     to BrandInfo("The Coffee Lab",    ReceiptCategory.CAFE),
        "CAFFE NERO"     to BrandInfo("Caffè Nero",        ReceiptCategory.CAFE, "caffenero.com"),
        "COSTA COFFEE"   to BrandInfo("Costa Coffee",      ReceiptCategory.CAFE, "costacoffee.com"),
        "FLOCAFE"        to BrandInfo("Flocafé",           ReceiptCategory.CAFE, "flocafe.gr"),
        "GLORIA JEAN"    to BrandInfo("Gloria Jean's",     ReceiptCategory.CAFE, "gloriajeans.com"),
        "SECOND CUP"     to BrandInfo("Second Cup",        ReceiptCategory.CAFE),
        "ΒΕΝΕΤΗΣ"        to BrandInfo("Βενέτης",           ReceiptCategory.CAFE, "venetis.gr"),
        "VENETIS"        to BrandInfo("Βενέτης",           ReceiptCategory.CAFE, "venetis.gr"),
        "ΤΕΡΚΕΝΛΗΣ"      to BrandInfo("Τερκενλής",         ReceiptCategory.CAFE),
        "GOODYS"         to BrandInfo("Goody's",           ReceiptCategory.CAFE, "goodys.gr"),
        "GOODY'S"        to BrandInfo("Goody's",           ReceiptCategory.CAFE, "goodys.gr"),
        "KFC"            to BrandInfo("KFC",               ReceiptCategory.CAFE, "kfc.com"),
        "MCDONALD"       to BrandInfo("McDonald's",        ReceiptCategory.CAFE, "mcdonalds.gr"),
        "BURGER KING"    to BrandInfo("Burger King",       ReceiptCategory.CAFE, "burgerking.com"),
        "BURGERKING"     to BrandInfo("Burger King",       ReceiptCategory.CAFE, "burgerking.com"),
        "PIZZA HUT"      to BrandInfo("Pizza Hut",         ReceiptCategory.CAFE, "pizzahut.gr"),
        "PIZZAHUT"       to BrandInfo("Pizza Hut",         ReceiptCategory.CAFE, "pizzahut.gr"),
        "DOMINOS"        to BrandInfo("Domino's",          ReceiptCategory.CAFE, "dominos.gr"),
        "DOMINO'S"       to BrandInfo("Domino's",          ReceiptCategory.CAFE, "dominos.gr"),
        "BARISTA"        to BrandInfo("Barista",           ReceiptCategory.CAFE),
        "ΠΙΤΑ ΤΟΥ ΠΑΠΠ"  to BrandInfo("Πίτα του Παππού", ReceiptCategory.CAFE),
        "ΜΠΑΡΜΠΑ ΣΤΑΘ"   to BrandInfo("Μπάρμπα Σταθης",  ReceiptCategory.CAFE),
        "ΓΥΡΑΔΙΚΟ"       to BrandInfo("Γυράδικο",         ReceiptCategory.CAFE),
        "ΣΟΥΒΛΑΤΖΙΔ"     to BrandInfo("Σουβλατζίδικο",    ReceiptCategory.CAFE),
        "ΨΗΣΤΑΡΙΑ"       to BrandInfo("Ψησταριά",         ReceiptCategory.CAFE),
        "ΤΑΒΕΡΝΑ"        to BrandInfo("Ταβέρνα",          ReceiptCategory.CAFE),
        "ΕΣΤΙΑΤΟΡΙΟ"     to BrandInfo("Εστιατόριο",       ReceiptCategory.CAFE),
        "RESTAURANT"     to BrandInfo("Εστιατόριο",       ReceiptCategory.CAFE),
        "ΖΑΧΑΡΟΠΛΑΣΤ"    to BrandInfo("Ζαχαροπλαστείο",  ReceiptCategory.CAFE),
        "ΑΡΤΟΠΟΙΕΙΟ"     to BrandInfo("Αρτοποιείο",       ReceiptCategory.CAFE),
        "ΦΟΥΡΝΟΣ"        to BrandInfo("Φούρνος",          ReceiptCategory.CAFE),
        "ΚΟΛΟΜΒΟΣ"       to BrandInfo("Κολόμβος",         ReceiptCategory.CAFE),
        "ΚΡΕΠΑ"          to BrandInfo("Κρεπερί",          ReceiptCategory.CAFE),
        "DELIVERY"       to BrandInfo("Delivery",         ReceiptCategory.CAFE),
        "EFOOD"          to BrandInfo("e-food",           ReceiptCategory.CAFE, "efood.gr"),
        "WOLT"           to BrandInfo("Wolt",             ReceiptCategory.CAFE, "wolt.com"),
        "BOX"            to BrandInfo("Box",              ReceiptCategory.CAFE, "box.gr"),

        // ── CLOTHING / FASHION ────────────────────────────────────────────────────
        "ZARA"           to BrandInfo("Zara",             ReceiptCategory.CLOTHING, "zara.com"),
        "H&M"            to BrandInfo("H&M",              ReceiptCategory.CLOTHING, "hm.com"),
        "BERSHKA"        to BrandInfo("Bershka",          ReceiptCategory.CLOTHING, "bershka.com"),
        "PULL&BEAR"      to BrandInfo("Pull & Bear",      ReceiptCategory.CLOTHING, "pullandbear.com"),
        "STRADIVARIUS"   to BrandInfo("Stradivarius",     ReceiptCategory.CLOTHING, "stradivarius.com"),
        "MANGO"          to BrandInfo("Mango",            ReceiptCategory.CLOTHING, "mango.com"),
        "MASSIMO DUTTI"  to BrandInfo("Massimo Dutti",    ReceiptCategory.CLOTHING, "massimodutti.com"),
        "MASSIMODUTTI"   to BrandInfo("Massimo Dutti",    ReceiptCategory.CLOTHING, "massimodutti.com"),
        "NEW YORKER"     to BrandInfo("New Yorker",       ReceiptCategory.CLOTHING, "newyorker.de"),
        "NEWYORKER"      to BrandInfo("New Yorker",       ReceiptCategory.CLOTHING, "newyorker.de"),
        "BENETTON"       to BrandInfo("Benetton",         ReceiptCategory.CLOTHING, "benetton.com"),
        "LACOSTE"        to BrandInfo("Lacoste",          ReceiptCategory.CLOTHING, "lacoste.com"),
        "TOMMY HILFIG"   to BrandInfo("Tommy Hilfiger",   ReceiptCategory.CLOTHING, "tommy.com"),
        "TOMMY HILF"     to BrandInfo("Tommy Hilfiger",   ReceiptCategory.CLOTHING, "tommy.com"),
        "RALPH LAUREN"   to BrandInfo("Ralph Lauren",     ReceiptCategory.CLOTHING, "ralphlauren.com"),
        "HUGO BOSS"      to BrandInfo("Hugo Boss",        ReceiptCategory.CLOTHING, "hugoboss.com"),
        "CALLIOPE"       to BrandInfo("Calliope",         ReceiptCategory.CLOTHING, "calliope.gr"),
        "SPRINGFIELD"    to BrandInfo("Springfield",      ReceiptCategory.CLOTHING, "springfield.com"),
        "ATTICA"         to BrandInfo("Attica",           ReceiptCategory.CLOTHING, "atticadepartmentstores.gr"),
        "INTIMISSIMI"    to BrandInfo("Intimissimi",      ReceiptCategory.CLOTHING, "intimissimi.com"),
        "CALZEDONIA"     to BrandInfo("Calzedonia",       ReceiptCategory.CLOTHING, "calzedonia.com"),
        "TEZENIS"        to BrandInfo("Tezenis",          ReceiptCategory.CLOTHING, "tezenis.com"),
        "OYSHO"          to BrandInfo("Oysho",            ReceiptCategory.CLOTHING, "oysho.com"),
        "FUNKY BUDDHA"   to BrandInfo("Funky Buddha",     ReceiptCategory.CLOTHING, "funkybuddha.com"),
        "FUNKYBUDDHA"    to BrandInfo("Funky Buddha",     ReceiptCategory.CLOTHING, "funkybuddha.com"),
        "CLEVER"         to BrandInfo("Clever",           ReceiptCategory.CLOTHING),
        "STAFF JEANS"    to BrandInfo("Staff Jeans",      ReceiptCategory.CLOTHING, "staffjeans.gr"),
        "STAFF JEAN"     to BrandInfo("Staff Jeans",      ReceiptCategory.CLOTHING, "staffjeans.gr"),
        "VERO MODA"      to BrandInfo("Vero Moda",        ReceiptCategory.CLOTHING, "veromoda.com"),
        "JACK JONES"     to BrandInfo("Jack & Jones",     ReceiptCategory.CLOTHING, "jackjones.com"),
        "JACK & JONES"   to BrandInfo("Jack & Jones",     ReceiptCategory.CLOTHING, "jackjones.com"),
        "ONLY"           to BrandInfo("Only",             ReceiptCategory.CLOTHING, "only.com"),
        "SELECTED"       to BrandInfo("Selected",         ReceiptCategory.CLOTHING, "selectedfashion.com"),
        "COTTON ON"      to BrandInfo("Cotton On",        ReceiptCategory.CLOTHING),
        "PROMOD"         to BrandInfo("Promod",           ReceiptCategory.CLOTHING),
        "CAMAIEU"        to BrandInfo("Camaïeu",          ReceiptCategory.CLOTHING),
        "C&A"            to BrandInfo("C&A",              ReceiptCategory.CLOTHING, "c-and-a.com"),
        "PRIMARK"        to BrandInfo("Primark",          ReceiptCategory.CLOTHING, "primark.com"),
        "ΓΥΝΑΙΚΕΙΑ ΡΟΥΧ" to BrandInfo("Γυναικεία Ρούχα", ReceiptCategory.CLOTHING),
        "ΑΝΔΡΙΚΑ ΡΟΥΧ"   to BrandInfo("Ανδρικά Ρούχα",   ReceiptCategory.CLOTHING),
        "ΠΑΙΔΙΚΑ ΡΟΥΧ"   to BrandInfo("Παιδικά Ρούχα",   ReceiptCategory.CLOTHING),

        // ── HOME / DIY ────────────────────────────────────────────────────────────
        "IKEA"           to BrandInfo("IKEA",             ReceiptCategory.HOME_DIY, "ikea.com"),
        "ΙΚΕΑ"           to BrandInfo("IKEA",             ReceiptCategory.HOME_DIY, "ikea.com"),
        "LEROY MERLIN"   to BrandInfo("Leroy Merlin",     ReceiptCategory.HOME_DIY, "leroymerlin.gr"),
        "LEROYMERLIN"    to BrandInfo("Leroy Merlin",     ReceiptCategory.HOME_DIY, "leroymerlin.gr"),
        "ΛΕΡΟΥΑ ΜΕΡΛΕΝ"  to BrandInfo("Leroy Merlin",     ReceiptCategory.HOME_DIY, "leroymerlin.gr"),
        "PRAKTIKER"      to BrandInfo("Praktiker",        ReceiptCategory.HOME_DIY, "praktiker.gr"),
        "JYSK"           to BrandInfo("JYSK",             ReceiptCategory.HOME_DIY, "jysk.gr"),
        "FOURLIS"        to BrandInfo("Fourlis",          ReceiptCategory.HOME_DIY, "fourlis.gr"),
        "ΚΛΙΝΙΚΟΝ"       to BrandInfo("Κλίνικον",         ReceiptCategory.HOME_DIY),
        "ΚΑΤΣΕΛΗΣ"       to BrandInfo("Κατσέλης",         ReceiptCategory.HOME_DIY),
        "ΕΠΙΠΛ"          to BrandInfo("Έπιπλα",           ReceiptCategory.HOME_DIY),
        "MOBILIER"       to BrandInfo("Mobilier",         ReceiptCategory.HOME_DIY),
        "ΧΑΛΙΑ"          to BrandInfo("Χαλιά",           ReceiptCategory.HOME_DIY),
        "ΚΟΥΖΙΝΑ"        to BrandInfo("Κουζινικά",        ReceiptCategory.HOME_DIY),
        "ΕΞΟΠΛΙΣΜΟΣ ΣΠ"  to BrandInfo("Εξοπλισμός Σπιτιού", ReceiptCategory.HOME_DIY),
        "OIKIA"          to BrandInfo("Oikia Online",     ReceiptCategory.HOME_DIY, "oikia.gr"),

        // ── BEAUTY / PERSONAL CARE ────────────────────────────────────────────────
        "HONDOS CENTER"  to BrandInfo("Hondos Center",    ReceiptCategory.BEAUTY, "hondoscenter.com"),
        "HONDOSCENTER"   to BrandInfo("Hondos Center",    ReceiptCategory.BEAUTY, "hondoscenter.com"),
        "ΧΟΝΤΟΣ"         to BrandInfo("Hondos Center",    ReceiptCategory.BEAUTY, "hondoscenter.com"),
        "DOUGLAS"        to BrandInfo("Douglas",          ReceiptCategory.BEAUTY, "douglas.gr"),
        "NOTINO"         to BrandInfo("Notino",           ReceiptCategory.BEAUTY, "notino.gr"),
        "SEPHORA"        to BrandInfo("Sephora",          ReceiptCategory.BEAUTY, "sephora.com"),
        "HOLLAND BARRET" to BrandInfo("Holland & Barrett",ReceiptCategory.BEAUTY, "hollandandbarrett.com"),
        "BEAUTY LAB"     to BrandInfo("The Beauty Lab",   ReceiptCategory.BEAUTY),
        "BEAUTYLAB"      to BrandInfo("The Beauty Lab",   ReceiptCategory.BEAUTY),
        "ΚΟΜΜΩΤΗΡΙΟ"     to BrandInfo("Κομμωτήριο",      ReceiptCategory.BEAUTY),
        "ΚΟΜΜΩΤ"         to BrandInfo("Κομμωτήριο",      ReceiptCategory.BEAUTY),
        "BARBERSHOP"     to BrandInfo("Barbershop",       ReceiptCategory.BEAUTY),
        "NAIL ART"       to BrandInfo("Nail Art",         ReceiptCategory.BEAUTY),
        "ΑΙΣΘΗΤΙΚΗ"      to BrandInfo("Αισθητική",        ReceiptCategory.BEAUTY),
        "ΑΙΣΘΗΤ"         to BrandInfo("Αισθητική",        ReceiptCategory.BEAUTY),
        "SPA"            to BrandInfo("SPA",              ReceiptCategory.BEAUTY),
        "MAKE UP"        to BrandInfo("Make Up",          ReceiptCategory.BEAUTY),
        "MAKEUP"         to BrandInfo("Make Up",          ReceiptCategory.BEAUTY),
        "ΠΕΡΙΠΟΙΗΣΗ"     to BrandInfo("Περιποίηση",       ReceiptCategory.BEAUTY),

        // ── TRANSPORT ─────────────────────────────────────────────────────────────
        "AEGEAN AIRLINES" to BrandInfo("Aegean Airlines", ReceiptCategory.TRANSPORT, "aegeanair.com"),
        "AEGEAN AIR"     to BrandInfo("Aegean Airlines",  ReceiptCategory.TRANSPORT, "aegeanair.com"),
        "OLYMPIC AIR"    to BrandInfo("Olympic Air",      ReceiptCategory.TRANSPORT, "olympicair.com"),
        "OLYMPICAIR"     to BrandInfo("Olympic Air",      ReceiptCategory.TRANSPORT, "olympicair.com"),
        "SKY EXPRESS"    to BrandInfo("Sky Express",      ReceiptCategory.TRANSPORT, "skyexpress.gr"),
        "SKYEXPRESS"     to BrandInfo("Sky Express",      ReceiptCategory.TRANSPORT, "skyexpress.gr"),
        "RYANAIR"        to BrandInfo("Ryanair",          ReceiptCategory.TRANSPORT, "ryanair.com"),
        "WIZZAIR"        to BrandInfo("Wizz Air",         ReceiptCategory.TRANSPORT, "wizzair.com"),
        "WIZZ AIR"       to BrandInfo("Wizz Air",         ReceiptCategory.TRANSPORT, "wizzair.com"),
        "EASYJET"        to BrandInfo("EasyJet",          ReceiptCategory.TRANSPORT, "easyjet.com"),
        "EASY JET"       to BrandInfo("EasyJet",          ReceiptCategory.TRANSPORT, "easyjet.com"),
        "VOLOTEA"        to BrandInfo("Volotea",          ReceiptCategory.TRANSPORT, "volotea.com"),
        "TRANSAVIA"      to BrandInfo("Transavia",        ReceiptCategory.TRANSPORT, "transavia.com"),
        "HELLENIC TRAIN" to BrandInfo("Hellenic Train",   ReceiptCategory.TRANSPORT, "hellenictrain.gr"),
        "HELLENICTRAIN"  to BrandInfo("Hellenic Train",   ReceiptCategory.TRANSPORT, "hellenictrain.gr"),
        "ΤΡΑΙΝΟΣΕ"       to BrandInfo("Hellenic Train",   ReceiptCategory.TRANSPORT, "hellenictrain.gr"),
        "TRAINOSE"       to BrandInfo("Hellenic Train",   ReceiptCategory.TRANSPORT, "hellenictrain.gr"),
        "BLUE STAR FER"  to BrandInfo("Blue Star Ferries",ReceiptCategory.TRANSPORT, "bluestarferries.com"),
        "BLUESTAR"       to BrandInfo("Blue Star Ferries",ReceiptCategory.TRANSPORT, "bluestarferries.com"),
        "ANEK LINES"     to BrandInfo("ΑΝΕΚ Lines",       ReceiptCategory.TRANSPORT, "anek.gr"),
        "ANEK"           to BrandInfo("ΑΝΕΚ Lines",       ReceiptCategory.TRANSPORT, "anek.gr"),
        "MINOAN LINES"   to BrandInfo("Minoan Lines",     ReceiptCategory.TRANSPORT, "minoan.gr"),
        "MINOAN"         to BrandInfo("Minoan Lines",     ReceiptCategory.TRANSPORT, "minoan.gr"),
        "ATTICA FERR"    to BrandInfo("Attica Ferries",   ReceiptCategory.TRANSPORT, "attica-group.com"),
        "SUPERFAST"      to BrandInfo("Superfast Ferries",ReceiptCategory.TRANSPORT, "superfast.com"),
        "SEAJET"         to BrandInfo("Seajet",           ReceiptCategory.TRANSPORT, "seajet.com"),
        "HELLENIC SEAW"  to BrandInfo("Hellenic Seaways", ReceiptCategory.TRANSPORT, "hellenicseaways.gr"),
        "UBER"           to BrandInfo("Uber",             ReceiptCategory.TRANSPORT, "uber.com"),
        "BEAT TAXI"      to BrandInfo("Beat",             ReceiptCategory.TRANSPORT, "thebeat.co"),
        "TAXIBEAT"       to BrandInfo("Taxibeat",         ReceiptCategory.TRANSPORT),
        "INDRIVER"       to BrandInfo("inDriver",         ReceiptCategory.TRANSPORT, "indriver.com"),
        "ΑΤΤΙΚΗ ΟΔΟΣ"    to BrandInfo("Αττική Οδός",      ReceiptCategory.TRANSPORT, "aodos.gr"),
        "ΕΓΝΑΤΙΑ ΟΔΟ"    to BrandInfo("Εγνατία Οδός",     ReceiptCategory.TRANSPORT),
        "ΠΑΡΚΙΝΓΚ"       to BrandInfo("Πάρκινγκ",         ReceiptCategory.TRANSPORT),
        "PARKING"        to BrandInfo("Parking",          ReceiptCategory.TRANSPORT),
        "ΚΤΕΛ"           to BrandInfo("ΚΤΕΛ",             ReceiptCategory.TRANSPORT),
        "ΟΑΣΑ"           to BrandInfo("ΟΑΣΑ",             ReceiptCategory.TRANSPORT, "oasa.gr"),
        "ΗΣΑΠ"           to BrandInfo("ΗΣΑΠ",             ReceiptCategory.TRANSPORT),
        "ΑΤΤΙΚΟ ΜΕΤΡΟ"   to BrandInfo("Μετρό Αθήνας",    ReceiptCategory.TRANSPORT),
        "STASY"          to BrandInfo("ΣΤΑΣΥ",            ReceiptCategory.TRANSPORT, "stasy.gr"),

        // ── PET / VET ─────────────────────────────────────────────────────────────
        "PETCITY"        to BrandInfo("PetCity",          ReceiptCategory.PET, "petcity.gr"),
        "PET CITY"       to BrandInfo("PetCity",          ReceiptCategory.PET, "petcity.gr"),
        "DOCTOR PET"     to BrandInfo("Doctor Pet",       ReceiptCategory.PET, "doctorpet.gr"),
        "DOCTORPET"      to BrandInfo("Doctor Pet",       ReceiptCategory.PET, "doctorpet.gr"),
        "ZOOPLUS"        to BrandInfo("Zooplus",          ReceiptCategory.PET, "zooplus.gr"),
        "LESVOS PET"     to BrandInfo("Lesvos Pet",       ReceiptCategory.PET),
        "LESVOSPET"      to BrandInfo("Lesvos Pet",       ReceiptCategory.PET),
        "PET SHOP"       to BrandInfo("Pet Shop",         ReceiptCategory.PET),
        "PETSHOP"        to BrandInfo("Pet Shop",         ReceiptCategory.PET),
        "ΚΤΗΝΙΑΤΡΕΙΟ"    to BrandInfo("Κτηνιατρείο",     ReceiptCategory.PET),
        "ΚΤΗΝΙΑΤΡ"       to BrandInfo("Κτηνιατρείο",     ReceiptCategory.PET),
        "VETERINAR"      to BrandInfo("Κτηνιατρείο",     ReceiptCategory.PET),
        "ΖΩΟΤΡΟΦ"        to BrandInfo("Ζωοτροφές",       ReceiptCategory.PET),
        "PET FOOD"       to BrandInfo("Pet Food",         ReceiptCategory.PET),

        // ── BOOKS / EDUCATION ─────────────────────────────────────────────────────
        "ΕΛΕΥΘΕΡΟΥΔΑΚΗΣ" to BrandInfo("Ελευθερουδάκης",  ReceiptCategory.BOOKS, "books.gr"),
        "ΕΛΕΥΘΕΡΟΥΔ"     to BrandInfo("Ελευθερουδάκης",  ReceiptCategory.BOOKS, "books.gr"),
        "BOOKS.GR"       to BrandInfo("Ελευθερουδάκης",  ReceiptCategory.BOOKS, "books.gr"),
        "ΠΟΛΙΤΕΙΑ"       to BrandInfo("Πολιτεία",        ReceiptCategory.BOOKS, "politeianet.gr"),
        "POLITEIA"       to BrandInfo("Πολιτεία",        ReceiptCategory.BOOKS, "politeianet.gr"),
        "ΙΑΝΟΣ"          to BrandInfo("Ιανός",           ReceiptCategory.BOOKS, "ianos.gr"),
        "IANOS"          to BrandInfo("Ιανός",           ReceiptCategory.BOOKS, "ianos.gr"),
        "GUTENBERG"      to BrandInfo("Gutenberg",       ReceiptCategory.BOOKS, "gutenberg.gr"),
        "ΨΥΧΟΓΙΟΣ"       to BrandInfo("Ψυχογιός",        ReceiptCategory.BOOKS, "psichogios.gr"),
        "PSICHOGIOS"     to BrandInfo("Ψυχογιός",        ReceiptCategory.BOOKS, "psichogios.gr"),
        "ΜΕΤΑΙΧΜΙΟ"      to BrandInfo("Μεταίχμιο",       ReceiptCategory.BOOKS, "metaixmio.gr"),
        "ΕΥΡΥΠΙΔΗΣ"      to BrandInfo("Ευρυπίδης",       ReceiptCategory.BOOKS),
        "EVRIPIDIS"      to BrandInfo("Ευρυπίδης",       ReceiptCategory.BOOKS),
        "PAPER PACK"     to BrandInfo("Paper Pack",       ReceiptCategory.BOOKS, "papershop.gr"),
        "PAPERSHOP"      to BrandInfo("Paper Pack",       ReceiptCategory.BOOKS, "papershop.gr"),
        "ΓΝΩΣΗ"          to BrandInfo("Γνώση",            ReceiptCategory.BOOKS),
        "ΠΕΔΙΟ"          to BrandInfo("Πεδίο",           ReceiptCategory.BOOKS),
        "ΒΙΒΛΙΟΠΩΛ"      to BrandInfo("Βιβλιοπωλείο",   ReceiptCategory.BOOKS),
        "BOOKSTORE"      to BrandInfo("Βιβλιοπωλείο",   ReceiptCategory.BOOKS),
        "ΧΑΡΤΟΠΩΛ"       to BrandInfo("Χαρτοπωλείο",    ReceiptCategory.BOOKS),
        "ΦΡΟΝΤΙΣΤΗΡΙΟ"   to BrandInfo("Φροντιστήριο",   ReceiptCategory.BOOKS),
        "ΦΡΟΝΤΙΣΤ"       to BrandInfo("Φροντιστήριο",   ReceiptCategory.BOOKS),
        "ΕΚΠΑΙΔΕΥΤ"      to BrandInfo("Εκπαιδευτήριο",  ReceiptCategory.BOOKS),
        "UNIVERSITY"     to BrandInfo("Πανεπιστήμιο",   ReceiptCategory.BOOKS),
        "ΠΑΝΕΠΙΣΤΗΜ"     to BrandInfo("Πανεπιστήμιο",   ReceiptCategory.BOOKS),

        // ── OPTICAL ───────────────────────────────────────────────────────────────
        "SYNOPTICA"      to BrandInfo("Synoptica",        ReceiptCategory.OPTICAL),
        "ΣΥΝΟΠΤΙΚ"       to BrandInfo("Synoptica",        ReceiptCategory.OPTICAL),
        "GRAND OPTICAL"  to BrandInfo("Grand Optical",    ReceiptCategory.OPTICAL, "grandoptical.gr"),
        "GRANDOPTICAL"   to BrandInfo("Grand Optical",    ReceiptCategory.OPTICAL, "grandoptical.gr"),
        "FIELMANN"       to BrandInfo("Fielmann",         ReceiptCategory.OPTICAL, "fielmann.gr"),
        "ALAIN AFFLELOU" to BrandInfo("Alain Afflelou",   ReceiptCategory.OPTICAL, "alainafflelou.com"),
        "AFFLELOU"       to BrandInfo("Alain Afflelou",   ReceiptCategory.OPTICAL),
        "OPTIC ZONE"     to BrandInfo("Optic Zone",       ReceiptCategory.OPTICAL),
        "OPTICZONE"      to BrandInfo("Optic Zone",       ReceiptCategory.OPTICAL),
        "OPTICAL PREMIU" to BrandInfo("Optical Premium",  ReceiptCategory.OPTICAL),
        "ΓΥΑΛΙΑ ΟΡΑΣ"    to BrandInfo("Γυαλιά Οράσεως",  ReceiptCategory.OPTICAL),
        "ΦΑΚΟΙ ΕΠΑΦ"     to BrandInfo("Φακοί Επαφής",    ReceiptCategory.OPTICAL),
        "ΟΦΘΑΛΜΟΛ"       to BrandInfo("Οφθαλμολόγος",    ReceiptCategory.OPTICAL),
        "ΟΠΤΙΚ"          to BrandInfo("Οπτικό",           ReceiptCategory.OPTICAL),

        // ── SPORTS / FITNESS ──────────────────────────────────────────────────────
        "INTERSPORT"     to BrandInfo("Intersport",       ReceiptCategory.SPORTS, "intersport.gr"),
        "DECATHLON"      to BrandInfo("Decathlon",        ReceiptCategory.SPORTS, "decathlon.gr"),
        "FOOT LOCKER"    to BrandInfo("Foot Locker",      ReceiptCategory.SPORTS, "footlocker.com"),
        "FOOTLOCKER"     to BrandInfo("Foot Locker",      ReceiptCategory.SPORTS, "footlocker.com"),
        "HOLMES PLACE"   to BrandInfo("Holmes Place",     ReceiptCategory.SPORTS, "holmesplace.com"),
        "HOLMESPLACE"    to BrandInfo("Holmes Place",     ReceiptCategory.SPORTS, "holmesplace.com"),
        "VIVERE"         to BrandInfo("Vivere",           ReceiptCategory.SPORTS, "vivere.gr"),
        "MCFIT"          to BrandInfo("McFit",            ReceiptCategory.SPORTS, "mcfit.com"),
        "ANYTIME FITN"   to BrandInfo("Anytime Fitness",  ReceiptCategory.SPORTS, "anytimefitness.com"),
        "ANYTIMEFITNES"  to BrandInfo("Anytime Fitness",  ReceiptCategory.SPORTS),
        "SPORTCAFE"      to BrandInfo("Sportcafe",        ReceiptCategory.SPORTS),
        "ΓΥΜΝΑΣΤΗΡΙΟ"    to BrandInfo("Γυμναστήριο",      ReceiptCategory.SPORTS),
        "ΓΥΜΝΑΣΤ"        to BrandInfo("Γυμναστήριο",      ReceiptCategory.SPORTS),
        "FITNESS CENTER" to BrandInfo("Fitness Center",   ReceiptCategory.SPORTS),
        "FITNESSCENTER"  to BrandInfo("Fitness Center",   ReceiptCategory.SPORTS),
        "CROSSFIT"       to BrandInfo("CrossFit",         ReceiptCategory.SPORTS),
        "YOGA"           to BrandInfo("Yoga Studio",      ReceiptCategory.SPORTS),
        "PILATES"        to BrandInfo("Pilates",          ReceiptCategory.SPORTS),
        "SWIMMING POOL"  to BrandInfo("Πισίνα",           ReceiptCategory.SPORTS),
        "ΚΟΛΥΜΒΗΤΗΡ"     to BrandInfo("Κολυμβητήριο",    ReceiptCategory.SPORTS),
        "NIKE STORE"     to BrandInfo("Nike",             ReceiptCategory.SPORTS, "nike.com"),
        "ADIDAS STORE"   to BrandInfo("Adidas",           ReceiptCategory.SPORTS, "adidas.com"),
        "PUMA STORE"     to BrandInfo("Puma",             ReceiptCategory.SPORTS, "puma.com"),

        // ── AUTO / CAR SERVICES ───────────────────────────────────────────────────
        "SPEEDY"         to BrandInfo("Speedy",           ReceiptCategory.AUTO, "speedy.gr"),
        "MIDAS"          to BrandInfo("Midas",            ReceiptCategory.AUTO, "midas.gr"),
        "EUROMASTER"     to BrandInfo("Euromaster",       ReceiptCategory.AUTO, "euromaster.gr"),
        "EUROMASTER"     to BrandInfo("Euromaster",       ReceiptCategory.AUTO, "euromaster.gr"),
        "BOSCH SERVICE"  to BrandInfo("Bosch Service",    ReceiptCategory.AUTO, "bosch.com"),
        "BOSCH AUTO"     to BrandInfo("Bosch Service",    ReceiptCategory.AUTO),
        "NORAUTO"        to BrandInfo("Norauto",          ReceiptCategory.AUTO),
        "ΕΛΑΣΤΙΚ"        to BrandInfo("Ελαστικά",         ReceiptCategory.AUTO),
        "ΕΛΑΣΤΙΚΑ"       to BrandInfo("Ελαστικά",         ReceiptCategory.AUTO),
        "TIRES"          to BrandInfo("Ελαστικά",         ReceiptCategory.AUTO),
        "ΑΝΤΑΛΛΑΚΤΙΚ"    to BrandInfo("Ανταλλακτικά",    ReceiptCategory.AUTO),
        "SPARE PARTS"    to BrandInfo("Ανταλλακτικά",    ReceiptCategory.AUTO),
        "ΣΥΝΕΡΓ ΑΥΤΟΚ"   to BrandInfo("Συνεργείο",       ReceiptCategory.AUTO),
        "CAR SERVICE"    to BrandInfo("Συνεργείο",       ReceiptCategory.AUTO),
        "AUTO SERVICE"   to BrandInfo("Συνεργείο",       ReceiptCategory.AUTO),
        "ΛΙΠΑΝΤΙΚ"       to BrandInfo("Λιπαντικά",       ReceiptCategory.AUTO),
        "ΜΠΑΤΑΡΙΑ"       to BrandInfo("Μπαταρία",        ReceiptCategory.AUTO),
        "ΦΑΝΟΠΟΙΕΙΟ"     to BrandInfo("Φανοποιείο",      ReceiptCategory.AUTO),
        "ΒΑΦΕΙΟ"         to BrandInfo("Βαφείο",          ReceiptCategory.AUTO),
        "ΓΕΦΥΡΑ"         to BrandInfo("Γέφυρα",          ReceiptCategory.AUTO),

        // ── MEDICAL ───────────────────────────────────────────────────────────────
        "ΙΑΤΡΙΚΟ ΚΕΝΤΡ"  to BrandInfo("Ιατρικό Κέντρο",  ReceiptCategory.MEDICAL),
        "ΔΙΑΓΝΩΣΤΙΚΟ"    to BrandInfo("Διαγνωστικό",     ReceiptCategory.MEDICAL),
        "ΚΛΙΝΙΚΗ"        to BrandInfo("Κλινική",         ReceiptCategory.MEDICAL),
        "ΝΟΣΟΚΟΜΕΙΟ"     to BrandInfo("Νοσοκομείο",      ReceiptCategory.MEDICAL),
        "ΙΑΤΡΕΙΟ"        to BrandInfo("Ιατρείο",         ReceiptCategory.MEDICAL),
        "ΟΔΟΝΤΙΑΤΡ"      to BrandInfo("Οδοντιατρείο",   ReceiptCategory.MEDICAL),
        "ΦΥΣΙΚΟΘΕΡΑΠ"    to BrandInfo("Φυσικοθεραπεία", ReceiptCategory.MEDICAL),
        "ΕΡΓΑΣΤΗΡ"       to BrandInfo("Εργαστήριο",      ReceiptCategory.MEDICAL),
        "ΕΞΕΤΑΣ"         to BrandInfo("Εξέταση",         ReceiptCategory.MEDICAL),
        "HOSPITAL"       to BrandInfo("Νοσοκομείο",      ReceiptCategory.MEDICAL),
        "CLINIC"         to BrandInfo("Κλινική",         ReceiptCategory.MEDICAL),
        "ΨΥΧΟΛΟΓΟΣ"      to BrandInfo("Ψυχολόγος",       ReceiptCategory.MEDICAL),
        "ΨΥΧΙΑΤΡΟΣ"      to BrandInfo("Ψυχίατρος",       ReceiptCategory.MEDICAL),
        "ΑΚΤΙΝΟΛΟΓ"      to BrandInfo("Ακτινολογία",     ReceiptCategory.MEDICAL),
        "ΥΠΕΡΗΧΟΣ"       to BrandInfo("Υπερηχογράφημα", ReceiptCategory.MEDICAL),

        // ── BILLS / UTILITIES ─────────────────────────────────────────────────────
        "ΔΕΔΔΗΕ"         to BrandInfo("ΔΕΔΔΗΕ",           ReceiptCategory.BILLS),
        "ΗΛΕΚΤΡΙΣΜΟΣ"    to BrandInfo("ΔΕΗ",             ReceiptCategory.BILLS),
        "ΦΥΣΙΚΟ ΑΕΡΙΟ"   to BrandInfo("Φυσικό Αέριο",    ReceiptCategory.BILLS),
        "ELPEDISON"      to BrandInfo("Elpedison",        ReceiptCategory.BILLS, "elpedison.gr"),
        "PROTERGIA"      to BrandInfo("Protergia",        ReceiptCategory.BILLS, "protergia.gr"),
        "NRG"            to BrandInfo("NRG",              ReceiptCategory.BILLS),
        "WIND"           to BrandInfo("Wind",             ReceiptCategory.BILLS, "wind.gr"),
        "NOVA"           to BrandInfo("Nova",             ReceiptCategory.BILLS, "nova.gr"),
        "ΕΛΤΑ"           to BrandInfo("ΕΛΤΑ",             ReceiptCategory.BILLS, "elta.gr"),
        "COURIER"        to BrandInfo("Courier",          ReceiptCategory.BILLS),
        "SPEEDEX"        to BrandInfo("Speedex",          ReceiptCategory.BILLS, "speedex.gr"),
        "ACS"            to BrandInfo("ACS Courier",      ReceiptCategory.BILLS, "acscourier.gr"),
        "GENIKI TAXYD"   to BrandInfo("Γενική Ταχυδρομική", ReceiptCategory.BILLS),
        "ΛΟΓΑΡΙΑΣΜ"      to BrandInfo("Λογαριασμός",     ReceiptCategory.BILLS),
        "ΕΦΟΡΙΑ"         to BrandInfo("Εφορία",           ReceiptCategory.BILLS),
        "TAXISNET"       to BrandInfo("TaxisNet",         ReceiptCategory.BILLS),
        "ΑΣΦΑΛΙΣΤ"       to BrandInfo("Ασφάλιση",        ReceiptCategory.BILLS),
        "INSURANCE"      to BrandInfo("Ασφάλιση",        ReceiptCategory.BILLS),
        "GENERALI"       to BrandInfo("Generali",         ReceiptCategory.BILLS, "generali.gr"),
        "INTERAMER"      to BrandInfo("Interamerican",    ReceiptCategory.BILLS, "interamerican.gr"),
        "ETHNIKI ASFA"   to BrandInfo("Εθνική Ασφαλιστική", ReceiptCategory.BILLS),
        "ALPHA ΑΣΦΑΛ"    to BrandInfo("Alpha Ασφαλιστική", ReceiptCategory.BILLS),
        "WATER"          to BrandInfo("ΕΥΔΑΠ",            ReceiptCategory.BILLS, "eydap.gr"),

        // ── REPAIRS / SERVICES ────────────────────────────────────────────────────
        "ΚΤΕΟ"           to BrandInfo("ΚΤΕΟ",             ReceiptCategory.REPAIRS),
        "ΣΥΝΕΡΓΕΙΟ"      to BrandInfo("Συνεργείο",        ReceiptCategory.REPAIRS),
        "ΒΟΥΛΚΑΝΙΖ"      to BrandInfo("Βουλκανιζατέρ",   ReceiptCategory.REPAIRS),
        "ΥΔΡΑΥΛΙΚ"       to BrandInfo("Υδραυλικός",      ReceiptCategory.REPAIRS),
        "ΗΛΕΚΤΡΟΛΟΓΟΣ"   to BrandInfo("Ηλεκτρολόγος",   ReceiptCategory.REPAIRS),
        "ΤΕΧΝΙΚΟΣ"       to BrandInfo("Τεχνικός",        ReceiptCategory.REPAIRS),
        "LOCKSMITH"      to BrandInfo("Κλειδαράς",       ReceiptCategory.REPAIRS),
        "ΚΛΕΙΔΑΡ"        to BrandInfo("Κλειδαράς",       ReceiptCategory.REPAIRS),
        "SERVICE"        to BrandInfo("Service",          ReceiptCategory.REPAIRS),
        "ΕΠΙΣΚΕΥ"        to BrandInfo("Επισκευή",         ReceiptCategory.REPAIRS),
        "ΒΑΨΙΜΟ"         to BrandInfo("Βάψιμο",          ReceiptCategory.REPAIRS),
        "ΜΑΣΤΟΡ"         to BrandInfo("Μάστορας",         ReceiptCategory.REPAIRS)
    )

    // Build normalized lookup (longest key first for greedy matching)
    private val brands: List<Pair<String, BrandInfo>> = raw
        .map { (k, v) -> normalize(k) to v }
        .sortedByDescending { it.first.length }

    /**
     * Finds the best-matching brand in [ocrText].
     * Returns the BrandInfo with the longest matching keyword (most specific match).
     */
    fun match(ocrText: String): BrandInfo? {
        val normalized = normalize(ocrText)
        for ((key, info) in brands) {
            if (key.length < 2) continue
            if (matches(normalized, key)) return info
        }
        return null
    }

    private fun matches(haystack: String, needle: String): Boolean {
        if (needle.length >= 5) return haystack.contains(needle)
        var from = 0
        while (true) {
            val idx = haystack.indexOf(needle, from)
            if (idx < 0) return false
            val before = if (idx > 0) haystack[idx - 1] else ' '
            val after  = if (idx + needle.length < haystack.length) haystack[idx + needle.length] else ' '
            if (!before.isLetterOrDigit() && !after.isLetterOrDigit()) return true
            from = idx + 1
        }
    }

    /**
     * Brand logo URL for a domain (auto-cached by Coil), or null.
     * Uses Google's favicon service which returns the highest-quality icon each site
     * offers (often the 180–256px apple-touch-icon) — free, no API key, follows redirects.
     * (Clearbit's free logo API was shut down by HubSpot.)
     */
    fun logoUrl(domain: String?): String? =
        domain?.let { "https://www.google.com/s2/favicons?domain=$it&sz=256" }

    fun normalize(text: String): String = text
        .uppercase(Locale.getDefault())
        // Collapse newlines/tabs/multiple spaces to a single space so multi-word brand
        // names still match when OCR wraps them across lines.
        .replace(Regex("\\s+"), " ")
        .replace("Ά","Α").replace("Έ","Ε").replace("Ή","Η")
        .replace("Ί","Ι").replace("Ό","Ο").replace("Ύ","Υ")
        .replace("Ώ","Ω").replace("Ϊ","Ι").replace("Ϋ","Υ")
        .replace("A","Α").replace("B","Β").replace("E","Ε")
        .replace("H","Η").replace("I","Ι").replace("K","Κ")
        .replace("M","Μ").replace("N","Ν").replace("O","Ο")
        .replace("P","Ρ").replace("T","Τ").replace("X","Χ")
        .replace("Y","Υ").replace("Z","Ζ")
}
