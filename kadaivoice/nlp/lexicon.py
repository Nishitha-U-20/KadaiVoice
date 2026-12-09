"""Word lists for the rule-based command parser (Tamil script, Tanglish and English).

This is a lookup table, not a language model: it only knows the words listed here.
Add more spellings freely; matching is by whole token (or token prefix where noted).
"""

# unit word -> canonical unit
UNITS = {
    "kg": "kg", "kgs": "kg", "kilo": "kg", "kilos": "kg", "kilogram": "kg", "கிலோ": "kg", "கிலோகிராம்": "kg",
    "g": "g", "gm": "g", "gms": "g", "gram": "g", "grams": "g", "கிராம்": "g",
    "litre": "litre", "liter": "litre", "litres": "litre", "liters": "litre", "ltr": "litre", "lit": "litre",
    "l": "litre", "லிட்டர்": "litre",
    "ml": "ml", "மில்லி": "ml",
    "packet": "packet", "packets": "packet", "pkt": "packet", "pack": "packet", "பாக்கெட்": "packet",
    "piece": "piece", "pieces": "piece", "pcs": "piece", "pc": "piece", "nos": "piece", "எண்ணம்": "piece",
}

# (from_unit, to_unit) -> multiplier
CONVERSIONS = {("g", "kg"): 0.001, ("kg", "g"): 1000.0, ("ml", "litre"): 0.001, ("litre", "ml"): 1000.0}

NUMBER_WORDS = {
    "one": 1, "oru": 1, "onru": 1, "ondru": 1, "ஒரு": 1, "ஒன்று": 1,
    "two": 2, "rendu": 2, "irandu": 2, "ரெண்டு": 2, "இரண்டு": 2,
    "three": 3, "moonu": 3, "moondru": 3, "மூணு": 3, "மூன்று": 3,
    "four": 4, "naalu": 4, "nangu": 4, "நாலு": 4, "நான்கு": 4,
    "five": 5, "anju": 5, "ainthu": 5, "அஞ்சு": 5, "ஐந்து": 5,
    "six": 6, "aaru": 6, "ஆறு": 6,
    "seven": 7, "ezhu": 7, "ஏழு": 7,
    "eight": 8, "ettu": 8, "எட்டு": 8,
    "nine": 9, "onbadhu": 9, "ஒன்பது": 9,
    "ten": 10, "pathu": 10, "பத்து": 10,
    "half": 0.5, "arai": 0.5, "ara": 0.5, "அரை": 0.5,
    "quarter": 0.25, "kaal": 0.25, "கால்": 0.25,
    "ondrarai": 1.5, "onnara": 1.5, "ஒன்றரை": 1.5,
    "rendarai": 2.5, "இரண்டரை": 2.5,
}

CURRENCY_EXACT = {"rs", "₹", "inr", "ரூ"}
CURRENCY_PREFIX = ("rupee", "rupai", "rubai", "ruba", "roobai", "ரூபாய்", "ரூபா")

# Words that separate several items in one command: "2 kilo arisi, 1 litre ennai"
SEPARATORS = (" and ", " matrum ", " mattrum ", " aur ", " & ", " + ", "மற்றும்")

# Tamil / Tanglish case suffixes that follow names after a hyphen or attached: Ramesh-ku, Ramesh-kitta
NAME_SUFFIXES = ("ukku", "kku", "ku", "kitta", "itta", "idam", "la", "ta", "oda",
                 "ுக்கு", "க்கு", "இடம்", "யிடம்", "ிடம்", "ோட")

# Intent words. Latin entries match a token PREFIX (so "kudutthaar" also catches "kudutthaarunga");
# Tamil-script entries match anywhere in the text.
REPAYMENT_WORDS = (
    "kudutthaar", "kuduthaar", "koduthaar", "kodutthaar", "kudutthar", "kuduthar", "koduthar", "kodutthar",
    "kattinaar", "kattinar", "kattitaar", "kattitar", "thirumbi", "thiruppi", "thanthaar", "thandhaar",
    "thandhar", "thanthar", "paid", "repaid", "repay", "returned", "settled", "settle", "received",
    "செலுத்தினார்", "கொடுத்தார்", "கட்டினார்", "திருப்பி", "வசூல்",
)
SALE_WORDS = (
    "sale", "sold", "sell", "vitten", "vittaen", "vithen", "vithaen", "vittom", "vitrom", "kuduthen", "kudutthen",
    "koduthen", "kodutthen", "panninen", "pannen", "pannitten",
    "eduthaanga", "eduthanga", "eduthar", "vaanginaanga", "vanginanga", "vaanginar", "vaanginaar",
    "விற்றேன்", "வித்தேன்", "விற்பனை", "கொடுத்தேன்", "எடுத்தாங்க", "எடுத்தார்", "வாங்கினாங்க", "வாங்கினார்",
)
UDHAAR_WORDS = ("udhaar", "uthaar", "udhar", "kadan", "baaki", "baki", "credit", "pending", "கடன்", "உதார்", "பாக்கி")
UPI_WORDS = ("upi", "gpay", "googlepay", "phonepe", "paytm")
EXPENSE_STRONG = ("selavu", "expense", "expenses", "spent", "spend", "kharchu", "செலவு")

# category -> keywords (only used when the command has no recognised product)
EXPENSE_CATEGORIES = {
    "Rent": ("rent", "vadagai", "வாடகை"),
    "Electricity": ("electricity", "current", "eb", "கரண்ட்", "மின்சாரம்"),
    "Transport": ("transport", "auto", "lorry", "load", "petrol", "டிரான்ஸ்போர்ட்"),
    "Salary": ("salary", "sambalam", "wages", "சம்பளம்"),
    "Packaging": ("packaging", "cover", "covers", "bag", "bags"),
    "Tea & snacks": ("tea", "coffee", "snacks", "டீ"),
    "Repairs": ("repair", "repairs", "service"),
}

# Hands-free commands (asked, not recorded). Latin = token prefix, Tamil = substring.
RESTOCK_WORDS = ("restock", "vandhuchu", "vanthuchu", "vandhadhu", "vandhathu", "vanthathu", "vanthadhu", "arrived",
                 "received", "வந்தது", "வந்துச்சு", "வந்தாச்சு")
QUERY_WORDS = ("kaatu", "kaattu", "kaami", "kaamikka", "sollu", "solunga", "solu", "evlo", "evvalavu", "evalo", "enna",
               "show", "tell", "how", "what", "status", "detail", "details", "balance", "list", "check",
               "evaluation", "evalution", "evalo", "ippo", "ippa",
               "காட்டு", "காட்டுங்க", "காண்பி", "காமி", "சொல்லு", "சொல்லுங்க", "எவ்வளவு", "என்ன")
STOCK_WORDS = ("stock", "stok", "sarakku", "sarukku", "iruppu", "irukku", "maal", "சரக்கு", "இருப்பு", "ஸ்டாக்", "இருக்கு")
ACCOUNT_WORDS = ("kanakku", "kanaku", "hisab", "hisaab", "account", "accounts", "sales", "profit", "labam", "laabam",
                 "vikkanai", "report", "summary", "today", "innaiku", "inniku",
                 "கணக்கு", "லாபம்", "விற்பனை", "சுருக்கம்", "இன்று", "இன்றைய")
UNDO_WORDS = ("undo", "cancel", "ratthu", "raththu", "rathu", "thirumba edu", "delete last", "remove last",
              "ரத்து", "நீக்கு", "அழி")
HELP_WORDS = ("help", "udhavi", "uthavi", "உதவி")
NEW_CUSTOMER_PATTERNS = (r"new customer\s+(.+)", r"pudhu customer\s+(.+)", r"puthu customer\s+(.+)",
                         r"புதிய வாடிக்கையாளர்\s+(.+)", r"புது வாடிக்கையாளர்\s+(.+)", r"புது customer\s+(.+)")

# Tokens that are never customer names.
STOPWORDS = {
    "ku", "kku", "ukku", "la", "ta", "um", "a", "ah", "va", "ne", "oda", "to", "for", "from", "the", "of", "by", "on",
    "in", "at", "is", "was", "he", "she", "avar", "avaru", "avanga", "bill", "rupees", "rupee", "give", "gave", "given",
    "today", "innaiku", "inniku", "sir", "madam", "anna", "akka", "amount", "add", "record", "note",
}

SAMPLE_COMMANDS = [
    ("Ramesh-ku 2 kilo arisi 120 rupees-ku sale panninen", "Tanglish sale"),
    ("Lakshmi 1 litre ennai 150 rupees udhaar-la kuduthen", "Tanglish udhaar sale"),
    ("Murugan 500 rupees kudutthaar udhaar", "Repayment"),
    ("Sold 2 kg sugar and 1 packet tea powder to Kavitha", "English, two items"),
    ("3 rupee chocolate 5", "Countable item"),
    ("Rent 8000 selavu", "Expense"),
    ("ரமேஷுக்கு 2 கிலோ அரிசி 120 ரூபாய்க்கு விற்றேன்", "Tamil sale"),
    ("செந்தில் 300 ரூபாய் கொடுத்தார் கடன்", "Tamil repayment"),
]

# Shown on the home screen as "things you can say"
SAY_EXAMPLES = [
    ("Ramesh 5 kg arisi 300 rupees", "ரமேஷ் 5 கிலோ அரிசி 300 ரூபாய்"),
    ("Kanakku kaatu", "கணக்கு காட்டு"),
    ("Stock kaatu", "ஸ்டாக் காட்டு"),
    ("Karthik udhaar evlo", "கார்த்திக் கடன் எவ்வளவு"),
]
