"""Word lists for the rule-based parser.

English, Tamil and Hindi, in Latin (romanised) and native script. Coverage is
deliberately partial: it handles the common ways workers say money, days and job
types. The optional LLM mode covers everything else.
"""

# --- numbers ---------------------------------------------------------------

SMALL = {
    # English
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
    "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13,
    "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
    "nineteen": 19, "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50,
    "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
    # Tamil, romanised
    "onnu": 1, "ondru": 1, "oru": 1, "rendu": 2, "irandu": 2, "moonu": 3, "munu": 3,
    "moondru": 3, "naalu": 4, "nalu": 4, "naangu": 4, "anju": 5, "ainthu": 5,
    "aaru": 6, "ezhu": 7, "yezhu": 7, "ettu": 8, "onbadhu": 9, "ombathu": 9,
    "pathu": 10, "irupathu": 20, "muppathu": 30, "naarpathu": 40, "nalupathu": 40,
    "aimbathu": 50, "arubathu": 60, "ezhubathu": 70, "enbathu": 80, "thonnooru": 90,
    # Hindi, romanised
    "ek": 1, "do": 2, "teen": 3, "chaar": 4, "char": 4, "paanch": 5, "panch": 5,
    "chhe": 6, "chah": 6, "chhah": 6, "saat": 7, "aath": 8, "nau": 9, "das": 10,
    "gyarah": 11, "barah": 12, "terah": 13, "chaudah": 14, "pandrah": 15,
    "solah": 16, "satrah": 17, "atharah": 18, "unnis": 19, "bees": 20,
    "pachchis": 25, "pachis": 25, "pachees": 25, "tees": 30, "chalis": 40,
    "chaalis": 40, "pachaas": 50, "pachas": 50, "sattar": 70, "assi": 80, "nabbe": 90,
    # Devanagari
    "एक": 1, "दो": 2, "तीन": 3, "चार": 4, "पांच": 5, "पाँच": 5, "छह": 6, "सात": 7,
    "आठ": 8, "नौ": 9, "दस": 10, "बीस": 20, "तीस": 30, "चालीस": 40, "पचास": 50,
    "साठ": 60, "सत्तर": 70, "अस्सी": 80, "नब्बे": 90,
    # Tamil script
    "ஒன்று": 1, "ஒரு": 1, "இரண்டு": 2, "மூன்று": 3, "நான்கு": 4, "ஐந்து": 5,
    "ஆறு": 6, "ஏழு": 7, "எட்டு": 8, "ஒன்பது": 9, "பத்து": 10, "இருபது": 20,
    "முப்பது": 30, "நாற்பது": 40, "ஐம்பது": 50, "அறுபது": 60, "எழுபது": 70,
    "எண்பது": 80, "தொண்ணூறு": 90,
}

# One word that already carries a full value (Tamil compounds like "ainooru" = 500).
ABS = {
    "irunooru": 200, "munnooru": 300, "naanooru": 400, "ainooru": 500,
    "ainnooru": 500, "aarunooru": 600, "ezhunooru": 700, "ennooru": 800,
    "thollayiram": 900, "irandaayiram": 2000, "moondraayiram": 3000,
    "naalaayiram": 4000, "ainthaayiram": 5000, "aaraayiram": 6000,
    "ezhaayiram": 7000, "ettaayiram": 8000, "onbathaayiram": 9000, "pathaayiram": 10000,
    "இருநூறு": 200, "முந்நூறு": 300, "நானூறு": 400, "ஐநூறு": 500, "அறுநூறு": 600,
    "எழுநூறு": 700, "எண்ணூறு": 800, "தொள்ளாயிரம்": 900, "இரண்டாயிரம்": 2000,
    "மூவாயிரம்": 3000, "நாலாயிரம்": 4000, "ஐயாயிரம்": 5000, "ஆறாயிரம்": 6000,
    "ஏழாயிரம்": 7000, "எட்டாயிரம்": 8000, "ஒன்பதாயிரம்": 9000, "பத்தாயிரம்": 10000,
}

MULT = {
    "hundred": 100, "sau": 100, "nooru": 100, "நூறு": 100, "सौ": 100,
    "thousand": 1000, "hazaar": 1000, "hazar": 1000, "hajar": 1000,
    "aayiram": 1000, "ayiram": 1000, "ஆயிரம்": 1000, "ஆயிரத்து": 1000,
    "हज़ार": 1000, "हजार": 1000, "k": 1000,
    "lakh": 100000, "lakhs": 100000, "lac": 100000, "லட்சம்": 100000, "लाख": 100000,
}
AFTER_DIGIT_ONLY = {"k"}

# "dedh hazaar" = 1500, "dhai sau" = 250, "saadhe chaar hazaar" = 4500
FRACTION = {"dedh": 1.5, "dhai": 2.5, "dhaai": 2.5, "डेढ़": 1.5, "डेढ": 1.5, "ढाई": 2.5}
HALF = {"saadhe", "sadhe", "sade", "साढ़े", "साढे"}
JOINERS = {"and", "aur", "matrum", "mattrum", "மற்றும்", "और"}

# --- keywords --------------------------------------------------------------

RUPEE = {
    "rs", "rupee", "rupees", "rupaye", "rupaya", "rupay", "₹", "inr",
    "ரூபாய்", "ரூபா", "ரூ", "रुपये", "रुपए", "रुपया", "रु",
}

ADVANCE = {"adv", "advnc"}  # plus anything starting with "advance"
ADVANCE_NATIVE = ("அட்வான்ஸ்", "முன்பணம்", "एडवांस", "अग्रिम", "पेशगी")

PENDING = {
    "balance", "pending", "remaining", "remain", "baaki", "baki", "bakki", "due",
    "outstanding", "meedhi", "meethi", "meedi", "pakki",
}
PENDING_NATIVE = ("மீதி", "நிலுவை", "பாக்கி", "बाकी", "शेष", "बकाया")

TOTAL = {"total", "agreed", "fixed", "quote", "quoted", "motham", "mottham", "kul"}
TOTAL_NATIVE = ("மொத்தம்", "कुल")

# "no advance", "advance illa", "advance nahi" ...
NEG = {
    "no", "not", "without", "illa", "illai", "illaama", "illama", "nahi", "nahin",
    "nhi", "zero", "nil", "none", "bina", "binaa", "vendam", "skip",
    "இல்லை", "இல்ல", "வேண்டாம்", "नहीं", "नही", "बिना",
}

# Tokens that follow a customer name: "Ravi veetla", "Suresh ke ghar", "Ravi ji"
NAME_POSTPOS = {
    "veetla", "veetu", "veettil", "veetula", "veettukku", "veetuku", "vittil", "vitla",
    "kitta", "kitte", "ke", "ki", "ka", "ji", "ku", "kku",
    "வீட்ல", "வீட்டில்", "வீட்டுல", "வீட்டுக்கு", "வீடு", "கிட்ட",
    "के", "की", "का", "जी",
}

HONORIFICS = {
    "mr", "mrs", "ms", "shri", "sri", "smt", "sir", "madam", "anna", "akka", "bhai",
    "bhaiya", "uncle", "aunty", "ji", "sahab", "saab", "ayya", "amma", "thambi",
    "thangai", "didi", "mama", "customer", "client",
}

STOP = {
    "work", "job", "kaam", "velai", "vela", "at", "for", "the", "a", "an", "is", "are",
    "was", "of", "to", "and", "in", "on", "by", "with", "from", "house", "home", "ghar",
    "veedu", "hai", "hain", "tha", "kar", "karna", "karo", "karni", "diya", "diye",
    "gave", "paid", "give", "pay", "has", "have", "had", "me", "my", "i", "he", "she",
    "they", "him", "her", "his", "please", "finish", "complete", "done", "ready", "till",
    "tak", "mudikkanum", "mudikka", "mudiyum", "kuduthutaru", "kuduthaar", "kudutharu",
    "kuduthanga", "kuduthutanga", "kuduthaanga", "koduthaar", "koduthutaru", "tharanum",
    "venum", "vendum", "pannanum", "panni", "pannu", "panna", "order", "agreement", "new",
    "today", "tomorrow", "next", "this", "week", "day", "days", "din", "naal", "naalaikku",
    "kal", "aaj", "indru", "indha", "anda", "ore", "oruvar", "rupees", "rupee", "rupaye",
    "rs", "khatam", "shop", "place", "flat", "office", "site", "need", "needs", "wants",
    "want", "also", "total", "advance", "balance", "pending", "after", "before", "agle",
    "adutha", "vaaram", "hafte", "ko", "se", "ne", "wala", "wali", "mein", "main",
    "வேலை", "கொடுத்தாங்க", "கொடுத்தார்", "முடிக்கணும்", "வேண்டும்", "வேணும்", "ரூபாய்",
    "काम", "घर", "है", "दिया", "दिए", "करना", "तक", "खत्म",
} | HONORIFICS

# Words that show which language a Latin-script utterance is in.
TA_HINTS = {
    "veetla", "veetu", "veettil", "kuduthutaru", "kuduthaar", "kudutharu", "kuduthanga",
    "kuduthutanga", "aayiram", "nooru", "rendu", "moonu", "naalu", "anju", "enakku",
    "evlo", "evvalavu", "illa", "illai", "aamam", "sari", "mudikkanum", "venum",
    "vendum", "naalaikku", "kitta", "pannanum", "irukku", "anna", "akka", "thevai",
    "velai", "onnu", "ezhu", "ettu", "pathu", "irupathu", "tharanum", "indru", "innaiku",
    "motham", "meedhi", "kuduthaanga", "koduthaar",
}
HI_HINTS = {
    "ke", "ki", "ka", "ko", "ghar", "kaam", "rupaye", "hazaar", "hazar", "diya", "diye",
    "baaki", "baki", "tak", "khatam", "karna", "nahi", "nahin", "haan", "kitna", "kitne",
    "mujhe", "bhai", "saadhe", "dhai", "dedh", "paanch", "chaar", "teen", "aaj", "kal",
    "ne", "wala", "hai", "hain", "bakaya", "kul", "mera", "meri", "paise", "paisa",
}
EN_HINTS = {
    "the", "at", "for", "and", "paid", "advance", "pending", "house", "work", "rupees",
    "finish", "by", "tomorrow", "balance", "owe", "owes", "how", "much", "does", "what",
    "total", "is", "my", "me", "to", "with", "no", "of",
}

# --- job types -------------------------------------------------------------
# Latin keywords of 5+ letters match as prefixes ("paint" -> "painting"); shorter
# ones must match exactly. Native-script keywords match as substrings.

WORKS = [
    ("Electrical wiring", ("wiring", "wire", "electric", "electrical", "electrician",
                           "switch", "mcb", "earthing", "inverter", "வயரிங்", "மின்",
                           "वायरिंग", "बिजली")),
    ("Plumbing", ("plumb", "plumbing", "pipe", "pipeline", "tap", "leak", "leakage",
                  "bathroom", "drain", "பிளம்பிங்", "குழாய்", "प्लंबिंग", "पाइप", "नल")),
    ("Painting", ("paint", "painting", "whitewash", "distemper", "colour", "color",
                  "பெயிண்ட்", "பெயின்ட்", "पेंट", "पेंटिंग", "रंग")),
    ("Carpentry", ("carpent", "carpenter", "furniture", "door", "cupboard", "wardrobe",
                   "cot", "table", "window", "woodwork", "தச்சு", "கதவு", "फर्नीचर",
                   "बढ़ई", "दरवाज़ा")),
    ("AC / appliance repair", ("ac", "fridge", "refrigerator", "washing", "tv", "cooler",
                               "geyser", "mixie", "fan", "ஏசி", "एसी", "फ्रिज")),
    ("Vehicle repair", ("bike", "car", "scooter", "engine", "mechanic", "garage", "tyre",
                        "tire", "clutch", "brake", "பைக்", "கார்", "बाइक", "गाड़ी")),
    ("Tailoring", ("tailor", "stitch", "stitching", "blouse", "dress", "shirt", "pant",
                   "alteration", "saree", "kurta", "தையல்", "ब्लाउज", "सिलाई")),
    ("Masonry / construction", ("tile", "tiles", "cement", "masonry", "construction",
                                "plaster", "brick", "flooring", "concrete", "roof",
                                "மேஸ்திரி", "टाइल", "सीमेंट")),
    ("Cleaning", ("clean", "cleaning", "pest", "சுத்தம்", "सफाई")),
]
GENERIC_WORK = ("service", "repair", "fixing", "installation", "install", "maintenance",
                "சர்வீஸ்", "सर्विस", "मरम्मत")
GENERIC_LABEL = "Repair / service"

# --- dates -----------------------------------------------------------------

DAYS = {
    # exact tokens
    "monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3, "friday": 4,
    "saturday": 5, "sunday": 6, "somvar": 0, "mangalvar": 1, "budhvar": 2,
    "guruvar": 3, "brihaspativar": 3, "shukravar": 4, "shanivar": 5, "ravivar": 6,
    "thingal": 0, "sevvai": 1, "budhan": 2, "viyazhan": 3, "velli": 4, "sani": 5,
    "gnayiru": 6, "nayiru": 6, "gnayiru": 6,
}
DAY_PREFIXES = {
    "thingalk": 0, "sevvaik": 1, "budhank": 2, "viyazhak": 3, "viyazhan": 3,
    "vellik": 4, "sanik": 5, "gnayirak": 6, "gnayirruk": 6, "nayirruk": 6,
}
DAYS_NATIVE = {
    "திங்கள்": 0, "செவ்வாய்": 1, "புதன்": 2, "வியாழ": 3, "வெள்ளி": 4, "சனி": 5,
    "ஞாயிறு": 6, "सोमवार": 0, "मंगलवार": 1, "बुधवार": 2, "गुरुवार": 3, "वीरवार": 3,
    "शुक्रवार": 4, "शनिवार": 5, "रविवार": 6,
}
TOMORROW = {"tomorrow", "tmrw", "naalaikku", "naalai", "kal"}
TOMORROW_NATIVE = ("நாளை", "कल")
TODAY = {"today", "aaj", "indru", "indhaiku", "innaiku"}
TODAY_NATIVE = ("இன்று", "आज")
DAY_AFTER = {"parso", "parson"}
DAY_AFTER_NATIVE = ("நாளை மறுநாள்", "परसों")
NEXT_WORDS = {"next", "agle", "adutha"}

DAY_UNITS = {
    "day": 1, "days": 1, "din": 1, "dino": 1, "naal": 1, "naatkal": 1, "naalil": 1,
    "நாள்": 1, "நாட்கள்": 1, "दिन": 1, "दिनों": 1,
    "week": 7, "weeks": 7, "hafte": 7, "vaaram": 7, "வாரம்": 7, "हफ्ते": 7,
}
ORDINAL = {"st", "nd", "rd", "th"}
TIME_WORDS = {"am", "pm", "baje", "mani", "மணி", "बजे", "hours", "hrs", "minutes", "min",
              "percent", "%", "o'clock", "oclock"}
MONTHS = {
    "jan": 1, "january": 1, "feb": 2, "february": 2, "mar": 3, "march": 3, "apr": 4,
    "april": 4, "may": 5, "jun": 6, "june": 6, "jul": 7, "july": 7, "aug": 8,
    "august": 8, "sep": 9, "sept": 9, "september": 9, "oct": 10, "october": 10,
    "nov": 11, "november": 11, "dec": 12, "december": 12,
}
MONTH_ABBR = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct",
              "Nov", "Dec"]

# --- ask / payment intents -------------------------------------------------

PAID = {
    "paid", "gave", "given", "received", "pay", "kuduthaar", "kuduthutaru", "kudutharu",
    "kuduthanga", "kuduthaanga", "koduthaar", "diye", "diya", "diyen", "mila", "mile",
    "de", "di",
}
PAID_NATIVE = ("கொடுத்த", "வழங்கி", "दिया", "दिए", "मिले", "मिला")
ALL_WORDS = {"total", "everyone", "all", "everybody", "who", "motham", "sabka", "sab", "kul"}
