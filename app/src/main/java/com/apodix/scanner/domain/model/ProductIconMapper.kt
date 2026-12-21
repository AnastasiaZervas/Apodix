package com.apodix.scanner.domain.model

import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.*
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import java.util.Locale

/**
 * Maps a product name (Greek) to a representative icon + accent color.
 * Uses a broad Greek grocery/pharmacy vocabulary so each line item in a
 * receipt gets a meaningful icon. Brand-level logos are handled separately.
 */
object ProductIconMapper {

    data class ProductVisual(val icon: ImageVector, val color: Color)

    private data class Rule(val keywords: List<String>, val visual: ProductVisual)

    // Colors
    private val cDairy   = Color(0xFF42A5F5)
    private val cBakery  = Color(0xFFBF8A49)
    private val cDrink   = Color(0xFF26C6DA)
    private val cWater   = Color(0xFF29B6F6)
    private val cCoffee  = Color(0xFF6D4C41)
    private val cAlcohol = Color(0xFF8E24AA)
    private val cMeat    = Color(0xFFE53935)
    private val cFish    = Color(0xFF26A69A)
    private val cVeggie  = Color(0xFF66BB6A)
    private val cFruit   = Color(0xFFFFB300)
    private val cSweet   = Color(0xFFEC407A)
    private val cPasta   = Color(0xFFFFA726)
    private val cFrozen  = Color(0xFF5C6BC0)
    private val cPharma  = Color(0xFF00897B)
    private val cCosmetic= Color(0xFFAB47BC)
    private val cClean   = Color(0xFF26C6DA)
    private val cPaper   = Color(0xFF78909C)
    private val cPet     = Color(0xFF8D6E63)
    private val cFuel    = Color(0xFFE64A19)
    private val cClothes = Color(0xFF7E57C2)
    private val cTobacco = Color(0xFF757575)
    private val cBaby    = Color(0xFFFF8A65)
    private val cDefault = Color(0xFF607D8B)

    private val rules = listOf(
        // Dairy
        Rule(listOf("ΓΑΛΑ", "ΓΙΑΟΥΡΤ", "ΤΥΡΙ", "ΦΕΤΑ", "ΒΟΥΤΥΡ", "ΚΡΕΜΑ ΓΑΛ", "ΓΡΑΒΙΕΡ", "ΚΑΣΕΡΙ", "ΓΑΛΑΚΤ", "ΕΔΑΜ", "ΓΟΥΝΤΑ", "ΑΝΘΟΤΥΡ", "ΜΑΝΟΥΡ", "ΜΟΤΣΑΡΕΛ", "ΠΑΡΜΕΖ"),
            ProductVisual(Icons.Rounded.Icecream, cDairy)),
        // Eggs
        Rule(listOf("ΑΥΓΑ", "ΑΥΓΟ"),
            ProductVisual(Icons.Rounded.Egg, cDairy)),
        // Bakery / bread
        Rule(listOf("ΨΩΜΙ", "ΤΟΣΤ", "ΑΡΤΟΣ", "ΦΡΥΓΑΝ", "ΚΟΥΛΟΥΡ", "ΤΣΟΥΡΕΚ", "ΖΥΜΗ", "ΑΡΤΟΠ", "ΣΦΟΛΙΑΤ", "ΚΡΟΥΑΣΑΝ", "ΜΠΑΓΚΕΤ"),
            ProductVisual(Icons.Rounded.BakeryDining, cBakery)),
        // Water
        Rule(listOf("ΝΕΡΟ", "ΝΕΡΑ", "ΜΕΤΑΛΛΙΚ"),
            ProductVisual(Icons.Rounded.WaterDrop, cWater)),
        // Soft drinks / juices
        Rule(listOf("ΑΝΑΨΥΚΤ", "ΧΥΜΟΣ", "ΧΥΜΟ", "COCA", "PEPSI", "ΠΟΡΤΟΚΑΛΑΔ", "ΛΕΜΟΝΑΔ", "ΓΚΑΖΟΖ", "SODA", "ΣΟΔΑ", "ENERGY", "SPRITE", "FANTA"),
            ProductVisual(Icons.Rounded.LocalDrink, cDrink)),
        // Coffee / tea
        Rule(listOf("ΚΑΦΕΣ", "ΚΑΦΕ", "ΦΡΑΠΕ", "ΕΣΠΡΕΣΟ", "ΝΕΣΚΑΦΕ", "ΤΣΑΙ", "ΡΟΦΗΜ", "ΚΑΚΑΟ", "COFFEE"),
            ProductVisual(Icons.Rounded.Coffee, cCoffee)),
        // Alcohol
        Rule(listOf("ΚΡΑΣΙ", "ΟΙΝΟΣ", "ΜΠΥΡΑ", "ΜΠΙΡΑ", "ΟΥΖΟ", "ΤΣΙΠΟΥΡ", "ΒΟΤΚΑ", "ΟΥΙΣΚΙ", "WHISKY", "ΡΑΚΗ", "ΛΙΚΕΡ", "VODKA", "GIN", "BEER", "WINE", "ΠΟΤΟ"),
            ProductVisual(Icons.Rounded.Liquor, cAlcohol)),
        // Meat / poultry
        Rule(listOf("ΚΟΤΟΠΟΥΛ", "ΚΡΕΑΣ", "ΧΟΙΡΙΝ", "ΜΟΣΧΑΡ", "ΑΡΝΙ", "ΚΙΜΑΣ", "ΛΟΥΚΑΝΙΚ", "ΜΠΕΙΚΟΝ", "ΖΑΜΠΟΝ", "ΓΑΛΟΠΟΥΛ", "ΣΟΥΤΖΟΥΚ", "ΜΠΙΦΤΕΚ", "ΣΝΙΤΣΕΛ", "ΠΑΝΣΕΤ", "ΜΠΡΙΖΟΛ", "ΣΑΛΑΜΙ"),
            ProductVisual(Icons.Rounded.LunchDining, cMeat)),
        // Fish / seafood
        Rule(listOf("ΨΑΡΙ", "ΨΑΡΙΑ", "ΣΟΛΟΜΟ", "ΤΟΝΟΣ", "ΓΑΡΙΔ", "ΚΑΛΑΜΑΡ", "ΜΠΑΚΑΛΙΑΡ", "ΤΣΙΠΟΥΡΑ", "ΛΑΒΡΑΚ", "ΣΑΡΔΕΛ", "ΘΑΛΑΣΣΙΝ", "ΧΤΑΠΟΔ"),
            ProductVisual(Icons.Rounded.SetMeal, cFish)),
        // Vegetables
        Rule(listOf("ΛΑΧΑΝΙΚ", "ΝΤΟΜΑΤ", "ΑΓΓΟΥΡ", "ΠΑΤΑΤ", "ΚΡΕΜΜΥΔ", "ΚΑΡΟΤ", "ΜΑΡΟΥΛ", "ΛΑΧΑΝΟ", "ΠΙΠΕΡΙ", "ΜΕΛΙΤΖΑΝ", "ΚΟΛΟΚΥΘ", "ΣΠΑΝΑΚ", "ΜΠΡΟΚΟΛ", "ΣΚΟΡΔ", "ΦΑΣΟΛΑΚ"),
            ProductVisual(Icons.Rounded.Eco, cVeggie)),
        // Fruit
        Rule(listOf("ΦΡΟΥΤ", "ΜΗΛΑ", "ΜΗΛΟ", "ΜΠΑΝΑΝ", "ΠΟΡΤΟΚΑΛ", "ΛΕΜΟΝ", "ΦΡΑΟΥΛ", "ΣΤΑΦΥΛ", "ΑΧΛΑΔ", "ΚΑΡΠΟΥΖ", "ΠΕΠΟΝ", "ΡΟΔΑΚΙΝ", "ΚΕΡΑΣ", "ΒΕΡΙΚΟΚ", "ΜΑΝΤΑΡΙΝ"),
            ProductVisual(Icons.Rounded.Spa, cFruit)),
        // Sweets / snacks
        Rule(listOf("ΣΟΚΟΛΑΤ", "ΜΠΙΣΚΟΤ", "ΓΛΥΚΟ", "ΚΕΙΚ", "ΚΡΟΥΑΣΑΝ", "ΓΑΡΙΔΑΚ", "ΠΑΤΑΤΑΚ", "ΤΣΙΠΣ", "CHIPS", "ΚΑΡΑΜΕΛ", "ΤΣΙΧΛ", "ΖΑΧΑΡΩΤ", "ΓΛΕΙΦΙΤΖ", "WAFER", "ΓΚΟΦΡΕΤ", "SNACK"),
            ProductVisual(Icons.Rounded.Cookie, cSweet)),
        // Pasta / rice / legumes
        Rule(listOf("ΜΑΚΑΡΟΝ", "ΖΥΜΑΡΙΚ", "ΡΥΖΙ", "ΦΑΚΕΣ", "ΦΑΣΟΛ", "ΡΕΒΥΘ", "ΚΡΙΘΑΡΑΚ", "ΠΕΝΕΣ", "ΣΠΑΓΓΕΤ", "PASTA", "ΧΥΛΟΠΙΤ"),
            ProductVisual(Icons.Rounded.RamenDining, cPasta)),
        // Frozen
        Rule(listOf("ΚΑΤΕΨ", "ΚΑΤΕΨΥΓ", "ΠΑΓΩΤ", "ΦΡΟΖΕΝ"),
            ProductVisual(Icons.Rounded.AcUnit, cFrozen)),
        // Oil / condiments
        Rule(listOf("ΕΛΑΙΟΛΑΔ", "ΛΑΔΙ", "ΞΥΔΙ", "ΑΛΑΤΙ", "ΠΙΠΕΡΙ", "ΜΟΥΣΤΑΡΔ", "ΚΕΤΣΑΠ", "ΜΑΓΙΟΝΕΖ", "ΣΑΛΤΣ", "ΜΕΛΙ", "ΖΑΧΑΡ", "ΑΛΕΥΡΙ"),
            ProductVisual(Icons.Rounded.Kitchen, cPasta)),
        // Pharmacy / health
        Rule(listOf("ΦΑΡΜΑΚ", "ΧΑΠΙ", "ΣΙΡΟΠ", "ΑΛΟΙΦ", "ΒΙΤΑΜΙΝ", "ΠΑΥΣΙΠΟΝ", "ΑΝΤΙΒΙΟ", "DEPON", "PANADOL", "ΓΑΖΑ", "ΕΠΙΔΕΣΜ", "ΣΥΡΙΓΓ", "ΘΕΡΜΟΜΕΤΡ", "ΟΡΟΣ", "ΨΕΚΑΣ"),
            ProductVisual(Icons.Rounded.Medication, cPharma)),
        // Cosmetics / hygiene
        Rule(listOf("ΣΑΜΠΟΥΑΝ", "ΑΦΡΟΛΟΥΤΡ", "ΣΑΠΟΥΝ", "ΟΔΟΝΤΟΚΡΕΜ", "ΟΔΟΝΤΟΒΟΥΡΤΣ", "ΑΠΟΣΜΗΤ", "ΚΡΕΜΑ", "ΞΥΡΑΦ", "ΒΑΜΒΑΚ", "ΣΕΡΒΙΕΤ", "ΤΑΜΠΟΝ", "ΚΑΛΛΥΝΤΙΚ", "ΑΡΩΜΑ", "MAKEUP", "ΜΑΣΚΑΡ"),
            ProductVisual(Icons.Rounded.Spa, cCosmetic)),
        // Cleaning
        Rule(listOf("ΑΠΟΡΡΥΠΑΝΤ", "ΧΛΩΡΙΝ", "ΚΑΘΑΡΙΣΤ", "ΣΦΟΥΓΓΑΡ", "ΓΑΝΤΙΑ", "ΜΑΛΑΚΤΙΚ", "ΣΚΟΝΗ ΠΛΥΝ", "ΥΓΡΟ ΠΙΑΤ", "ΑΠΟΛΥΜΑΝΤ", "ΚΑΘΑΡΙΟΤ"),
            ProductVisual(Icons.Rounded.CleaningServices, cClean)),
        // Paper goods
        Rule(listOf("ΧΑΡΤΙ ΥΓΕΙΑΣ", "ΧΑΡΤΟΠΕΤΣΕΤ", "ΧΑΡΤΙ ΚΟΥΖΙΝ", "ΧΑΡΤΟΜΑΝΤ", "ΑΛΟΥΜΙΝΟΧΑΡΤ", "ΜΕΜΒΡΑΝ", "ΣΑΚΟΥΛ"),
            ProductVisual(Icons.Rounded.Description, cPaper)),
        // Baby
        Rule(listOf("ΠΑΝΑ", "ΠΑΝΕΣ", "ΒΡΕΦΙΚ", "ΜΩΡΟ", "BABY", "ΜΩΡΟΜΑΝΤ"),
            ProductVisual(Icons.Rounded.ChildCare, cBaby)),
        // Pets
        Rule(listOf("ΣΚΥΛ", "ΓΑΤ", "ΖΩΟΤΡΟΦ", "PET", "ΚΡΟΚΕΤ", "ΑΜΜΟΣ ΓΑΤ"),
            ProductVisual(Icons.Rounded.Pets, cPet)),
        // Fuel
        Rule(listOf("ΒΕΝΖΙΝ", "ΠΕΤΡΕΛΑΙ", "DIESEL", "UNLEAD", "ΑΜΟΛΥΒΔ", "ΚΑΥΣΙΜ", "LPG", "ΥΓΡΑΕΡΙ"),
            ProductVisual(Icons.Rounded.LocalGasStation, cFuel)),
        // Clothing
        Rule(listOf("ΜΠΛΟΥΖ", "ΠΑΝΤΕΛΟΝ", "ΦΟΡΕΜ", "ΠΑΠΟΥΤΣ", "ΚΑΛΤΣ", "ΕΣΩΡΟΥΧ", "ΤΖΗΝ", "ΦΟΥΤΕΡ", "ΜΠΟΥΦΑΝ", "ΦΟΥΣΤ"),
            ProductVisual(Icons.Rounded.Checkroom, cClothes)),
        // Tobacco
        Rule(listOf("ΤΣΙΓΑΡ", "ΚΑΠΝΟΣ", "ΑΝΑΠΤΗΡ", "MARLBORO", "WINSTON", "CAMEL"),
            ProductVisual(Icons.Rounded.SmokingRooms, cTobacco)),
    )

    fun visualFor(productName: String): ProductVisual {
        val n = normalize(productName)
        for (rule in rules) {
            if (rule.keywords.any { n.contains(it) }) return rule.visual
        }
        return ProductVisual(Icons.Rounded.ShoppingBag, cDefault)
    }

    private fun normalize(text: String): String = text
        .uppercase(Locale.getDefault())
        .replace("Ά", "Α").replace("Έ", "Ε").replace("Ή", "Η")
        .replace("Ί", "Ι").replace("Ό", "Ο").replace("Ύ", "Υ")
        .replace("Ώ", "Ω").replace("Ϊ", "Ι").replace("Ϋ", "Υ")
}
