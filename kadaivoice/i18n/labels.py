"""English / Tamil UI labels. translate() has no Streamlit dependency so it is unit-testable.
Modes: 'en', 'ta', or 'both' (shows "English · தமிழ்" so owners can read either)."""

LABELS: dict[str, tuple[str, str]] = {
    # navigation
    "nav_home": ("Home", "முகப்பு"), "nav_voice": ("Record", "பதிவு"), "nav_udhaar": ("Udhaar", "கடன்"),
    "nav_stock": ("Stock", "சரக்கு"), "nav_expenses": ("Expenses", "செலவு"), "nav_summary": ("Summary", "சுருக்கம்"),
    "menu": ("Menu", "மெனு"), "back_mic": ("Back to microphone", "மைக்கிற்கு திரும்ப"), "nav_manual": ("Type / form", "தட்டச்சு / படிவம்"),
    "manual_page_title": ("Type or fill a form", "தட்டச்சு அல்லது படிவம்"),
    "manual_page_note": ("Use this when the microphone is not convenient. Review, then save.",
                         "மைக் வசதியில்லை என்றால் இதை பயன்படுத்துங்கள். சரிபார்த்து சேமிக்கவும்."),
    "type_instead": ("⌨️ Type instead", "⌨️ தட்டச்சு செய்ய"),
    "say_title": ("You can say", "இப்படி சொல்லலாம்"),
    "ans_accounts": ("Today's accounts", "இன்றைய கணக்கு"),
    "ans_recorded": ("Recorded", "பதிவு செய்யப்பட்டது"), "ans_stock": ("Stock now", "தற்போதைய ஸ்டாக்"),
    "undo": ("↩️ Undo this", "↩️ இதை ரத்து செய்"),
    "mic_tap_start": ("Tap the mic to start listening", "கேட்க மைக்கை தட்டவும்"),
    "mic_listening_now": ("Listening… speak anytime", "கேட்டுக்கொண்டிருக்கிறேன்… எப்போதும் பேசலாம்"),
    "mic_thinking": ("Working on it…", "பார்க்கிறேன்…"), "mic_speaking": ("Speaking…", "பதில் சொல்கிறேன்…"),
    "mic_paused": ("Paused. Tap the mic to listen again.", "நிறுத்தப்பட்டது. மீண்டும் கேட்க மைக்கை தட்டவும்."),
    "mic_denied": ("Microphone is blocked", "மைக் தடுக்கப்பட்டுள்ளது"), "mic_network": ("No internet, retrying…", "இணையம் இல்லை, மீண்டும் முயல்கிறேன்…"),
    "mic_unsupported": ("This browser cannot listen", "இந்த பிரவுசரில் கேட்க முடியாது"),
    "mic_denied_help": ("Allow the microphone in the browser address bar, then tap the mic.",
                        "பிரவுசர் முகவரிப் பட்டியில் மைக்கை அனுமதித்து, மைக்கை தட்டவும்."),
    "mic_unsupported_help": ("Please open this app in Chrome or Edge. You can still type below.",
                             "Chrome அல்லது Edge-ல் திறக்கவும். கீழே தட்டச்சும் செய்யலாம்."),
    "mic_no_tamil_voice": ("This device has no Tamil voice, so replies are spoken in English. Edge on Windows has Tamil voices.",
                           "இந்த சாதனத்தில் தமிழ் குரல் இல்லை, எனவே பதில் ஆங்கிலத்தில் பேசப்படும்."),
    "mic_unlock_help": ("Tap the mic once so the browser allows spoken replies.", "பதில்கள் பேச, மைக்கை ஒருமுறை தட்டவும்."),
    "sound_on": ("Voice reply on", "குரல் பதில் இயக்கம்"), "sound_off": ("Voice reply off", "குரல் பதில் நிறுத்தம்"),
    "app_tagline": ("Voice-first shop book", "குரல் வழி கடை கணக்கு"),
    "language": ("Language", "மொழி"),
    # greetings / hero
    "greet_morning": ("Good morning", "காலை வணக்கம்"), "greet_afternoon": ("Good afternoon", "மதிய வணக்கம்"),
    "greet_evening": ("Good evening", "மாலை வணக்கம்"),
    "hero_say": ("Say it, we'll write it down", "சொல்லுங்க, நாங்க எழுதிக்கிறோம்"),
    "hero_example": ("Try saying", "இப்படி சொல்லுங்க"),
    # quick actions
    "act_voice": ("🎙️ Record sale", "🎙️ விற்பனை பதிவு"), "act_expense": ("💸 Add expense", "💸 செலவு சேர்"),
    "act_udhaar": ("📒 Udhaar book", "📒 கடன் புத்தகம்"),
    # dashboard
    "m_sales": ("Today's sales", "இன்றைய விற்பனை"), "m_expenses": ("Expenses", "செலவு"),
    "m_profit": ("Profit", "லாபம்"), "m_udhaar": ("Udhaar to collect", "வர வேண்டிய கடன்"),
    "m_stock": ("Low stock items", "குறைந்த சரக்கு"),
    "m_bills": ("{n} bills", "{n} பில்கள்"), "m_debtors": ("{n} customers", "{n} வாடிக்கையாளர்கள்"),
    "m_profit_sub": ("after goods cost and expenses", "சரக்கு விலை, செலவு போக"),
    "m_collected": ("collected {v}", "வசூல் {v}"),
    "m_all_ok": ("all stocked", "எல்லாம் இருப்பு"), "m_restock": ("restock soon", "விரைவில் வாங்கவும்"),
    "last7": ("Last 7 days", "கடந்த 7 நாட்கள்"), "sales": ("Sales", "விற்பனை"), "expenses": ("Expenses", "செலவு"),
    "udhaar_book": ("Udhaar book", "கடன் புத்தகம்"), "stock_alerts": ("Stock alerts", "சரக்கு எச்சரிக்கை"),
    "recent_sales": ("Today's bills", "இன்றைய பில்கள்"), "top_items": ("Top sellers today", "இன்று அதிகம் விற்றவை"),
    "no_dues": ("No pending udhaar. Well done!", "பாக்கி எதுவும் இல்லை!"),
    "no_low": ("All items are well stocked.", "எல்லா சரக்கும் போதுமான அளவு உள்ளது."),
    "no_sales_today": ("No bills yet today. Record your first sale.", "இன்று இன்னும் பில் இல்லை. முதல் விற்பனையை பதிவு செய்யுங்கள்."),
    "left": ("{q} {u} left", "{q} {u} மீதம்"), "min_level": ("alert at {q}", "{q}-ல் எச்சரிக்கை"),
    # voice page
    "voice_title": ("Record a sale, payment or expense", "விற்பனை, வசூல், செலவு பதிவு"),
    "voice_note": ("Tap the mic and speak, or type below. Review the result before saving.",
                   "மைக்கை தட்டி பேசுங்க, அல்லது கீழே தட்டச்சு செய்யுங்க. சேமிக்கும் முன் சரிபார்க்கவும்."),
    "command": ("Your command", "உங்கள் கட்டளை"),
    "command_ph": ("Ramesh-ku 2 kilo arisi 120 rupees-ku sale panninen", "ரமேஷுக்கு 2 கிலோ அரிசி 120 ரூபாய்க்கு விற்றேன்"),
    "understand": ("✅ Understand", "✅ புரிந்துகொள்"), "clear": ("Clear", "அழி"),
    "samples": ("Try a sample command", "மாதிரி கட்டளைகள்"),
    "check_save": ("Check and save", "சரிபார்த்து சேமி"),
    "found_sale": ("Sale", "விற்பனை"), "found_repay": ("Udhaar payment", "கடன் வசூல்"), "found_exp": ("Expense", "செலவு"),
    "customer": ("Customer", "வாடிக்கையாளர்"), "walkin": ("Walk-in customer", "வழக்கமான வாடிக்கையாளர் இல்லை"),
    "payment": ("Payment", "பணம் செலுத்தும் முறை"), "cash": ("Cash", "ரொக்கம்"), "upi": ("UPI", "UPI"), "udhaar": ("Udhaar", "கடன்"),
    "product": ("Product", "பொருள்"), "qty": ("Quantity", "அளவு"), "amount": ("Amount (₹)", "தொகை (₹)"),
    "total": ("Total", "மொத்தம்"), "in_stock": ("In stock: {q} {u}", "இருப்பு: {q} {u}"),
    "save_sale": ("💾 Save sale", "💾 விற்பனையை சேமி"), "save_repay": ("💾 Save payment", "💾 வசூலை சேமி"),
    "save_exp": ("💾 Save expense", "💾 செலவை சேமி"),
    "balance_now": ("Current balance: {v}", "தற்போதைய பாக்கி: {v}"),
    "category": ("Category", "வகை"), "note": ("Note", "குறிப்பு"),
    "manual_title": ("Manual sale form", "கையால் பதிவு படிவம்"),
    "manual_hint": ("Amount 0 = use list price", "தொகை 0 என்றால் விலைப்பட்டியல் விலை"),
    "saved_sale": ("Sale saved: {v}", "விற்பனை சேமிக்கப்பட்டது: {v}"),
    "saved_repay": ("Payment saved: {v}", "வசூல் சேமிக்கப்பட்டது: {v}"),
    "saved_exp": ("Expense saved: {v}", "செலவு சேமிக்கப்பட்டது: {v}"),
    "saved_credit": ("Credit saved: {v}", "கடன் சேமிக்கப்பட்டது: {v}"),
    "time": ("Time", "நேரம்"), "tamil_name": ("Tamil name", "தமிழ் பெயர்"),
    "saved_customer": ("Customer added", "வாடிக்கையாளர் சேர்க்கப்பட்டார்"),
    "saved_product": ("Product added", "பொருள் சேர்க்கப்பட்டது"),
    "saved_stock": ("Stock updated", "இருப்பு புதுப்பிக்கப்பட்டது"),
    "saved_price": ("Prices updated", "விலை புதுப்பிக்கப்பட்டது"),
    "pick_something": ("Type or speak a command first.", "முதலில் கட்டளையை தட்டச்சு செய்யுங்கள் அல்லது சொல்லுங்கள்."),
    # parser messages
    "e_empty": ("Nothing to read yet. Type or speak a command.", "படிக்க எதுவும் இல்லை. கட்டளை சொல்லுங்கள்."),
    "e_unknown": ("Could not understand this. Try: customer, quantity, item, amount, and 'sale' or 'udhaar'.",
                  "புரியவில்லை. வாடிக்கையாளர், அளவு, பொருள், தொகை என சொல்லுங்கள்."),
    "e_no_product": ("No product from your list was found. Pick one below or check the spelling.",
                     "உங்கள் பட்டியலில் பொருள் கிடைக்கவில்லை. கீழே தேர்வு செய்யுங்கள்."),
    "e_no_amount": ("No amount heard. Say it like '500 rupees'.", "தொகை கேட்கவில்லை. '500 ரூபாய்' என சொல்லுங்கள்."),
    "e_no_customer": ("Customer not recognised. Pick one below.", "வாடிக்கையாளர் தெரியவில்லை. கீழே தேர்வு செய்யுங்கள்."),
    "w_qty_assumed": ("Quantity for {a} not heard, assumed 1. Please check.", "{a} அளவு கேட்கவில்லை, 1 என வைத்துள்ளோம்."),
    "w_unit_mismatch": ("{a}: heard {b}, but it is sold in {c}. Please check the quantity.", "{a}: {b} என கேட்டது, ஆனால் {c} அலகில் விற்கப்படுகிறது."),
    "w_total_not_split": ("You said ₹{a} for several items. Prices below come from your price list; edit if needed.",
                          "பல பொருட்களுக்கு ₹{a} என்றீர்கள். கீழே விலைப்பட்டியல் விலை உள்ளது."),
    "w_udhaar_needs_customer": ("Udhaar needs a customer. Pick one below.", "கடனுக்கு வாடிக்கையாளர் தேவை. கீழே தேர்வு செய்யுங்கள்."),
    "w_more_than_one_customer": ("Several customers match ({a}). Pick the right one.", "பல வாடிக்கையாளர்கள் பொருந்துகிறார்கள் ({a}). சரியானதை தேர்வு செய்யுங்கள்."),
    # voice widget
    "mic_tap": ("Tap to speak", "பேச தட்டவும்"), "mic_listening": ("Listening… tap to stop", "கேட்கிறேன்… நிறுத்த தட்டவும்"),
    "mic_unsupported": ("Voice input is not available in this browser. Please type the command.",
                        "இந்த பிரவுசரில் குரல் வசதி இல்லை. கட்டளையை தட்டச்சு செய்யுங்கள்."),
    "mic_filled": ("Heard. Check the text below, then tap Understand.", "கேட்டது. கீழே உள்ள உரையை சரிபார்த்து 'புரிந்துகொள்' தட்டவும்."),
    "mic_error": ("Could not hear you ({e}). Try again or type.", "கேட்க முடியவில்லை ({e}). மீண்டும் முயற்சிக்கவும்."),
    "mic_lang": ("Speaking language", "பேசும் மொழி"),
    "mic_honest": ("Voice uses your browser's speech recognition (Chrome or Edge, needs internet). Accuracy varies, so always check before saving.",
                   "குரல் வசதி உங்கள் பிரவுசரின் பேச்சு அறிதலை பயன்படுத்துகிறது (Chrome/Edge, இணையம் தேவை). சேமிக்கும் முன் சரிபார்க்கவும்."),
    # udhaar page
    "ud_title": ("Udhaar book", "கடன் புத்தகம்"), "ud_total": ("Total to collect", "மொத்தம் வர வேண்டியது"),
    "ud_customers": ("Customers with dues", "பாக்கி உள்ளவர்கள்"), "search": ("Search customer", "வாடிக்கையாளர் தேடு"),
    "ud_pick": ("Open a customer's ledger", "வாடிக்கையாளர் கணக்கை திற"),
    "ud_balance": ("Balance", "பாக்கி"), "ud_history": ("History", "வரலாறு"), "ud_none": ("No entries yet.", "பதிவுகள் இல்லை."),
    "ud_repay": ("Record payment received", "வசூல் பதிவு"), "ud_credit": ("Add credit given", "கடன் கொடுத்தது சேர்"),
    "ud_remind": ("📲 Remind on WhatsApp", "📲 WhatsApp நினைவூட்டல்"), "ud_no_phone": ("Add a phone number to send reminders.", "நினைவூட்ட தொலைபேசி எண் சேர்க்கவும்."),
    "ud_add_cust": ("Add new customer", "புதிய வாடிக்கையாளர்"), "name": ("Name", "பெயர்"), "name_ta": ("Name in Tamil (optional)", "தமிழ் பெயர் (விருப்பம்)"),
    "phone": ("Phone (optional)", "தொலைபேசி (விருப்பம்)"), "add": ("Add", "சேர்"), "save": ("Save", "சேமி"),
    "date": ("Date", "தேதி"), "type": ("Type", "வகை"), "credit": ("Credit", "கடன்"), "repayment": ("Payment", "வசூல்"),
    "all_clear": ("All clear", "பாக்கி இல்லை"), "owes": ("owes", "பாக்கி"),
    # stock page
    "st_title": ("Stock", "சரக்கு"), "st_items": ("Products", "பொருட்கள்"), "st_value": ("Stock value (cost)", "சரக்கு மதிப்பு (விலை)"),
    "st_only_low": ("Show low stock only", "குறைந்த சரக்கு மட்டும்"), "unit": ("Unit", "அலகு"), "price": ("Selling price (₹)", "விற்பனை விலை (₹)"),
    "cost": ("Cost price (₹)", "வாங்கிய விலை (₹)"), "stock": ("Stock", "இருப்பு"), "alert_at": ("Alert when stock is at or below", "இந்த அளவு அல்லது குறைவாக இருந்தால் எச்சரிக்கை"),
    "aliases": ("Other names, comma separated", "மற்ற பெயர்கள், கமா இட்டு"), "st_add": ("Add product", "புதிய பொருள்"),
    "st_restock": ("Add stock", "சரக்கு சேர்"), "st_prices": ("Change prices", "விலை மாற்று"), "status": ("Status", "நிலை"),
    "low": ("Low", "குறைவு"), "ok": ("OK", "சரி"), "qty_added": ("Quantity received", "வந்த அளவு"),
    # expenses page
    "ex_title": ("Expenses", "செலவுகள்"), "ex_add": ("Add expense", "செலவு சேர்"), "ex_month": ("Last 30 days", "கடந்த 30 நாட்கள்"),
    "ex_by_cat": ("By category", "வகை வாரியாக"), "ex_list": ("Recent expenses", "சமீபத்திய செலவுகள்"), "ex_none": ("No expenses yet.", "செலவுகள் இல்லை."),
    "ex_total": ("Total, last 30 days", "மொத்தம், 30 நாட்கள்"),
    # summary page
    "su_title": ("Daily summary", "தினசரி சுருக்கம்"), "su_pick": ("Choose a day", "நாளை தேர்வு செய்"),
    "su_text": ("In words", "வார்த்தைகளில்"), "su_download": ("⬇️ Download CSV", "⬇️ CSV பதிவிறக்கம்"),
    "su_bills": ("Bills of the day", "அன்றைய பில்கள்"), "su_exp": ("Expenses of the day", "அன்றைய செலவுகள்"),
    "su_cash": ("Cash + UPI", "ரொக்கம் + UPI"), "su_given": ("Udhaar given", "கடன் கொடுத்தது"), "su_collected": ("Udhaar collected", "கடன் வசூல்"),
    "su_gross": ("Gross profit", "மொத்த லாபம்"),
    # category names (stored in English in the DB; shown translated)
    "cat_Rent": ("Rent", "வாடகை"), "cat_Electricity": ("Electricity", "மின்சாரம்"), "cat_Transport": ("Transport", "போக்குவரத்து"),
    "cat_Salary": ("Salary", "சம்பளம்"), "cat_Packaging": ("Packaging", "பேக்கிங்"), "cat_Tea & snacks": ("Tea & snacks", "டீ, சிற்றுண்டி"),
    "cat_Repairs": ("Repairs", "பழுது"), "cat_Other": ("Other", "மற்றவை"),
    "unit_kg": ("kg", "கிலோ"), "unit_g": ("g", "கிராம்"), "unit_litre": ("litre", "லிட்டர்"), "unit_ml": ("ml", "மி.லி"),
    "unit_packet": ("packet", "பாக்கெட்"), "unit_piece": ("piece", "எண்ணம்"),
    # generic
    "error_prefix": ("Could not save", "சேமிக்க முடியவில்லை"), "footer": ("Demo data is included. Delete data/kadaivoice.db to start fresh.",
                                                                          "மாதிரி தரவு உள்ளது. புதிதாக தொடங்க data/kadaivoice.db ஐ நீக்கவும்."),
}


# Short numeric captions ("5 kg left"): numbers and units read the same in both languages,
# so bilingual mode shows them once instead of repeating "5 kg left · 5 கிலோ மீதம்".
COMPACT = {"m_bills", "m_debtors", "m_collected", "left", "min_level", "in_stock", "balance_now"}


def translate(key: str, mode: str = "both", **kw) -> str:
    en, ta = LABELS[key]
    if mode == "both" and key in COMPACT:
        mode = "en"
    if kw:
        en, ta = en.format(**kw), ta.format(**kw)
    if mode == "en":
        return en
    if mode == "ta":
        return ta
    return f"{en} · {ta}" if en != ta else en
