# KadaiVoice · கடை வாய்ஸ்

A hands-free voice shop book for small kirana stores. The home screen is **only a microphone**. The
shopkeeper just speaks, in Tamil, English or Tanglish, and the app records it and answers back aloud.

Python · Streamlit · SQLite · Pandas · no API keys

## Run it

```powershell
pip install streamlit pandas tzdata
streamlit run app.py          # opens http://localhost:8501
```
or with Docker: `docker compose up --build`.
Use **Chrome or Edge**, allow the microphone, and tap the mic once. Tests: `python -m unittest discover -s tests -t .`

## How it works for the shopkeeper

The mic is always listening. Say things naturally; the app records or answers and speaks the reply.

| Say | What happens |
|---|---|
| `Ramesh-ku 2 kilo arisi 120 rupees-ku sale panninen` | Records the sale, reduces stock, replies "பதிவு செய்தேன்…" |
| `Lakshmi 1 litre ennai 150 rupees udhaar-la kuduthen` | Records a sale on udhaar for Lakshmi |
| `3 rupee chocolate 5` / `oru chocolate` | Records 5 (or 1) ₹3 chocolates |
| `Murugan 500 rupees kudutthaar` | Records a udhaar payment received |
| `Rent 8000 selavu` | Records an expense |
| `2 kg arisi vandhuchu` | Adds stock (restock) |
| `கணக்கு காட்டு` / `kanakku kaatu` | Shows today's accounts and speaks them |
| `ஸ்டாக் காட்டு` / `stock kaatu` / `arisi evlo irukku` | Shows all stock, or one item |
| `Karthik udhaar evlo` / `udhaar kaatu` | Shows one customer's balance, or everyone who owes |
| `selavu evlo` | Shows today's expenses |
| `undo` / `ரத்து` | Reverses the last thing recorded |
| `new customer Suresh` | Adds a customer |
| `help` | Lists what you can say |

Details appear only when asked (one card under the mic), never as a dashboard. There are no graphs.
Replies are spoken in Tamil (if the device has a Tamil voice) or English. The menu (☰) opens the Udhaar,
Stock, Expenses, Summary and Type/form screens, and switches language: **EN + தமிழ்**, **English**, **தமிழ்**.
A collapsed "Type instead" box on Home works as the keyboard fallback.

When the app is not sure it **asks instead of guessing**: missing quantity ("எவ்வளவு?"), udhaar with no
name, several matching customers, more than the stock available, a payment bigger than the balance.
Sentences it cannot read are answered with "புரியவில்லை". Everything it records can be undone.

## What is real, and what depends on your browser

* **Always-on listening** uses the browser's built-in speech recognition (Web Speech API), restarted
  automatically whenever the browser stops it. It needs Chrome or Edge, internet, the microphone permission, one
  tap on the mic the first time, and the tab must stay open. After a page reload the mic restarts by itself only if
  the browser remembers the permission; otherwise tap it. Audio goes to the browser vendor's speech service, not to this app.
* **Spoken replies** use the device's text-to-speech. Tamil needs a Tamil voice installed (Edge on Windows has good ones).
  Without one the app speaks the English reply and says so. The mic pauses while the app speaks so it does not hear itself.
* **Understanding is a rule-based parser, not AI.** It knows the words in `kadaivoice/nlp/lexicon.py` plus
  product and customer names in the database (fuzzy matching, Tamil script and Tanglish). Add more spellings
  or product aliases there or in the Stock screen. Unusual sentences will be refused, not guessed.
* The recogniser works in one language at a time: use the 🗣 button on the mic to switch between Tamil and English.
  Tamil mode writes English loan words in Tamil script (ரைஸ், சுகர்); common ones are built in as aliases.
* The accuracy of speech-to-text on noisy shop floors varies. This was tested with a mocked speech engine in a real
  browser engine and with typed text; test the real microphone on your demo device before presenting.
* No login: one shopkeeper on a trusted device.

## How numbers are defined
* **Profit** = sales − cost of goods (cost price × qty at time of sale) − expenses. Udhaar bills count as sales.
* **Udhaar balance** is always calculated from ledger rows. Saving a sale is one transaction (bill, items, stock, udhaar).
* Restocking changes quantity only; it is not counted as an expense.

## Project layout
```
app.py                  Shell: header, menu, language, page dispatch
kadaivoice/
  nlp/                  lexicon, parser (record commands), router (record vs question vs undo)
  services/assistant.py Hands-free brain: records or answers, writes the Tamil/English reply
  services/             billing, udhaar, inventory, expenses, dashboard, summary, undo
  voice/                component.py + frontend/index.html (always-on mic and speech)
  ui/                   theme, components, answer cards, pages (home = mic)
  db/ repositories/     SQLite schema, demo data, all SQL
tests/                  parser, assistant, services, UI smoke
```

## Configuration
Copy `.env.example` to `.env` to change shop name, default language or demo-data behaviour (`KADAI_RESET_DEMO=1` resets demo data on start).

## Known limits
Single user, no authentication, no printing, no GST, no barcode, SQLite only, prices as floating-point rupees (fine for a prototype).
