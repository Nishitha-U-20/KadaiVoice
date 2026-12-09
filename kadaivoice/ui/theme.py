"""Visual identity: banana-leaf green, turmeric, chilli red, on a pale sage ground.
Type: Baloo Thambi 2 (headings, Tamil + Latin) and Hind Madurai (body, Tamil + Latin).
Fonts load from Google Fonts when online; the fallback stack keeps the app usable offline."""
import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Baloo+Thambi+2:wght@500;700;800&family=Hind+Madurai:wght@400;500;600;700&display=swap');
:root{
  --kv-bg:#EEF3EE; --kv-surface:#FFFFFF; --kv-ink:#0F2A24; --kv-muted:#566B64;
  --kv-green:#0B6B4F; --kv-green-dark:#084C39; --kv-leaf:#E0F0E7; --kv-turmeric:#F4B400; --kv-turmeric-soft:#FFF3CC;
  --kv-chilli:#C8372D; --kv-chilli-soft:#FBE6E3; --kv-indigo:#2E3F8F; --kv-indigo-soft:#E4E8F8; --kv-line:#D3DED7;
  --kv-radius:18px; --kv-head:'Baloo Thambi 2','Noto Sans Tamil',system-ui,sans-serif;
  --kv-body:'Hind Madurai','Noto Sans Tamil',system-ui,-apple-system,'Segoe UI',sans-serif;
}
.stApp{background:var(--kv-bg);}
.stApp, .stApp p, .stApp label, .stApp li, .stApp input, .stApp textarea, .stApp button, .stApp td, .stApp th,
.stApp [data-baseweb="select"]{font-family:var(--kv-body);color:var(--kv-ink);}
.stApp p, .stApp label, .stApp li{font-size:1.08rem;line-height:1.55;}
h1,h2,h3,h4{font-family:var(--kv-head)!important;color:var(--kv-ink)!important;letter-spacing:0;line-height:1.2!important;}
header[data-testid="stHeader"], footer, #MainMenu, [data-testid="stToolbar"], [data-testid="stDecoration"]{display:none!important;}
[data-testid="stMainBlockContainer"], .block-container{max-width:1080px;padding:1rem 1rem 4rem!important;}
[data-testid="stSidebar"], [data-testid="collapsedControl"]{display:none!important;}

/* top bar + nav */
.kv-brand{display:flex;align-items:center;gap:.7rem;margin:.2rem 0 .4rem;}
.kv-logo{width:46px;height:46px;border-radius:14px;background:var(--kv-green);display:grid;place-items:center;font-size:1.5rem;
  box-shadow:inset 0 -4px 0 var(--kv-turmeric);}
.kv-brand b{font-family:var(--kv-head);font-size:1.5rem;font-weight:800;line-height:1;}
.kv-brand small{display:block;color:var(--kv-muted);font-size:.9rem;}
.st-key-nav div[role="radiogroup"], .st-key-lang div[role="radiogroup"]{display:flex;flex-wrap:nowrap;gap:.5rem;overflow-x:auto;
  padding:.2rem .1rem .5rem;scrollbar-width:none;}
.st-key-nav div[role="radiogroup"]::-webkit-scrollbar{display:none;}
.st-key-nav label, .st-key-lang label{background:var(--kv-surface);border:1.5px solid var(--kv-line);border-radius:999px;
  padding:.55rem 1.05rem;margin:0!important;cursor:pointer;white-space:nowrap;flex:0 0 auto;min-height:3rem;display:flex;align-items:center;
  transition:background .15s,border-color .15s;}
.st-key-nav label>div:first-child, .st-key-lang label>div:first-child{display:none!important;}
.st-key-nav label p, .st-key-lang label p{font-weight:600;font-size:1.02rem;margin:0;}
.st-key-nav label:has(input:checked), .st-key-lang label:has(input:checked){background:var(--kv-green);border-color:var(--kv-green);}
.st-key-nav label:has(input:checked) p, .st-key-lang label:has(input:checked) p{color:#fff!important;}
.st-key-lang label{min-height:2.4rem;padding:.25rem .8rem;}
.st-key-lang label p{font-size:.9rem;}
.st-key-nav label:focus-within, .st-key-lang label:focus-within{outline:3px solid var(--kv-turmeric);outline-offset:2px;}

/* hero */
.kv-hero{position:relative;overflow:hidden;background:var(--kv-green-dark);color:#fff;border-radius:24px;padding:1.4rem 1.4rem 1.3rem;
  margin:.3rem 0 1rem;
  background-image:radial-gradient(circle,rgba(244,180,0,.55) 2.2px,transparent 2.6px);background-size:26px 26px;background-position:right -6px top -6px;}
.kv-hero::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,var(--kv-green-dark) 52%,rgba(8,76,57,.0) 100%);pointer-events:none;}
.kv-hero>*{position:relative;z-index:1;}
.kv-hero .kv-greet{font-size:1rem;opacity:.85;}
.kv-hero h1{color:#fff!important;font-size:2.1rem;margin:.15rem 0 .1rem;font-weight:800;}
.kv-hero .kv-date{opacity:.8;font-size:.98rem;}
.kv-bubble{display:inline-block;max-width:min(100%,560px);margin-top:1rem;background:var(--kv-turmeric);color:#2B2100;border-radius:18px 18px 18px 4px;
  padding:.7rem 1rem;font-weight:600;font-size:1.05rem;line-height:1.4;box-shadow:0 6px 0 rgba(0,0,0,.18);}
.kv-bubble small{display:block;font-weight:500;opacity:.75;font-size:.85rem;margin-top:.15rem;}

/* metric grid */
.kv-grid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:.8rem;margin:.2rem 0 1.2rem;}
.kv-card{background:var(--kv-surface);border:1.5px solid var(--kv-line);border-radius:var(--kv-radius);padding:.9rem 1rem;min-width:0;}
.kv-chip{width:2.4rem;height:2.4rem;border-radius:12px;display:grid;place-items:center;font-size:1.25rem;margin-bottom:.5rem;}
.kv-chip.green{background:var(--kv-leaf);} .kv-chip.amber{background:var(--kv-turmeric-soft);}
.kv-chip.red{background:var(--kv-chilli-soft);} .kv-chip.indigo{background:var(--kv-indigo-soft);}
.kv-card .lbl{color:var(--kv-muted);font-size:.95rem;line-height:1.25;}
.kv-card .val{font-family:var(--kv-head);font-weight:800;font-size:1.7rem;line-height:1.15;white-space:nowrap;}
.kv-card .val.neg{color:var(--kv-chilli);}
.kv-card .sub{color:var(--kv-muted);font-size:.85rem;margin-top:.15rem;}
.kv-card.alert{border-color:var(--kv-chilli);background:#FFF8F7;}

/* section heading */
.kv-h{font-family:var(--kv-head);font-weight:700;font-size:1.35rem;margin:1.2rem 0 .5rem;}
.kv-h small{font-family:var(--kv-body);color:var(--kv-muted);font-weight:500;font-size:.95rem;margin-left:.4rem;}

/* ruled notebook = the udhaar book */
.kv-note{background-color:#FBFDFF;border:1.5px solid var(--kv-line);border-radius:var(--kv-radius);padding:.3rem 1rem .5rem 3.1rem;position:relative;
  background-image:repeating-linear-gradient(to bottom,transparent 0,transparent 2.74rem,#CFE0EE 2.74rem,#CFE0EE 2.8rem);background-position:0 .3rem;}
.kv-note::before{content:"";position:absolute;left:2.2rem;top:0;bottom:0;width:2px;background:#E9A5A0;}
.kv-note::after{content:"";position:absolute;left:.75rem;top:.9rem;width:.7rem;height:.7rem;border-radius:50%;background:var(--kv-bg);
  box-shadow:0 2.8rem 0 var(--kv-bg),0 5.6rem 0 var(--kv-bg);border:1.5px solid var(--kv-line);}
.kv-row{display:flex;justify-content:space-between;align-items:baseline;gap:.8rem;height:2.8rem;line-height:2.8rem;overflow:hidden;}
.kv-row .who{font-weight:600;font-size:1.12rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.kv-row .who small{color:var(--kv-muted);font-weight:400;margin-left:.4rem;font-size:.88rem;}
.kv-row .amt{font-family:var(--kv-head);font-weight:800;font-size:1.2rem;color:var(--kv-chilli);white-space:nowrap;}
.kv-row .amt.ok{color:var(--kv-green);}
.kv-empty{padding:1rem 0;color:var(--kv-muted);}

/* stock rows */
.kv-stock{background:var(--kv-surface);border:1.5px solid var(--kv-line);border-radius:14px;padding:.6rem .9rem;margin-bottom:.5rem;}
.kv-stock .top{display:flex;justify-content:space-between;gap:.6rem;font-weight:600;}
.kv-stock .bar{height:8px;border-radius:99px;background:#E7ECE9;margin-top:.4rem;overflow:hidden;}
.kv-stock .bar i{display:block;height:100%;background:var(--kv-chilli);border-radius:99px;}
.kv-stock .bar i.ok{background:var(--kv-green);}
.kv-stock small{color:var(--kv-muted);}

/* chips / badges */
.kv-badge{display:inline-block;padding:.15rem .7rem;border-radius:99px;font-weight:700;font-size:.9rem;}
.kv-badge.green{background:var(--kv-leaf);color:var(--kv-green-dark);} .kv-badge.red{background:var(--kv-chilli-soft);color:var(--kv-chilli);}
.kv-badge.amber{background:var(--kv-turmeric-soft);color:#7A5A00;} .kv-badge.indigo{background:var(--kv-indigo-soft);color:var(--kv-indigo);}
.kv-summary{background:var(--kv-surface);border:1.5px solid var(--kv-line);border-left:8px solid var(--kv-turmeric);border-radius:var(--kv-radius);
  padding:1rem 1.2rem;font-size:1.12rem;line-height:1.7;}
.kv-note-hint{color:var(--kv-muted);font-size:.95rem;}

/* controls: big, finger-friendly */
.stButton>button, .stDownloadButton>button, .stFormSubmitButton>button, [data-testid="stBaseButton-secondary"], [data-testid="stBaseButton-primary"],
[data-testid="stLinkButton"] a{min-height:3.4rem;border-radius:14px;font-weight:700;font-size:1.1rem;border:1.5px solid var(--kv-line);
  background:var(--kv-surface);color:var(--kv-ink);padding:.5rem 1rem;transition:transform .08s,background .15s;}
.stButton>button:hover, [data-testid="stLinkButton"] a:hover{border-color:var(--kv-green);color:var(--kv-green-dark);}
.stButton>button:active{transform:scale(.98);}
button[kind="primary"], [data-testid="stBaseButton-primary"], .stFormSubmitButton>button[kind="primaryFormSubmit"]{background:var(--kv-green)!important;
  color:#fff!important;border-color:var(--kv-green)!important;}
button[kind="primary"]:hover, [data-testid="stBaseButton-primary"]:hover{background:var(--kv-green-dark)!important;color:#fff!important;}
button:focus-visible, a:focus-visible, input:focus-visible, textarea:focus-visible{outline:3px solid var(--kv-turmeric)!important;outline-offset:2px;}
.stTextInput input, .stNumberInput input, .stTextArea textarea, .stDateInput input{font-size:1.12rem!important;min-height:3rem;border-radius:12px!important;}
.stTextArea textarea{min-height:5.5rem;}
.stSelectbox [data-baseweb="select"]>div{min-height:3rem;font-size:1.1rem;border-radius:12px;}
[data-testid="stWidgetLabel"] p{font-weight:600;}
[data-testid="stExpander"]{background:var(--kv-surface);border:1.5px solid var(--kv-line)!important;border-radius:var(--kv-radius);}
[data-testid="stExpander"] summary p{font-weight:700;}
[data-testid="stForm"]{background:var(--kv-surface);border:1.5px solid var(--kv-line);border-radius:var(--kv-radius);}
[data-testid="stAlert"]{border-radius:14px;}
[data-testid="stDataFrame"]{border:1.5px solid var(--kv-line);border-radius:14px;overflow:hidden;}
.st-key-confirm{background:var(--kv-surface);border:2px solid var(--kv-green);border-radius:var(--kv-radius);padding:1rem;}


/* home: answer card + hints */
.kv-heard{text-align:center;color:var(--kv-muted);font-size:1.15rem;margin:.2rem 0 .6rem;overflow-wrap:anywhere;}
.st-key-answer{background:var(--kv-surface);border:1.5px solid var(--kv-line);border-radius:22px;padding:1rem 1.1rem;margin-bottom:1rem;}
.kv-anstitle{font-family:var(--kv-head);font-weight:800;font-size:1.5rem;margin-bottom:.4rem;}
.kv-anstitle.green{color:var(--kv-green);} .kv-anstitle.amber{color:#8A6400;} .kv-anstitle.red{color:var(--kv-chilli);}
.kv-lines{margin:.2rem 0 .5rem;}
.kv-line{display:flex;justify-content:space-between;gap:1rem;padding:.65rem .2rem;border-bottom:1.5px dashed var(--kv-line);font-size:1.25rem;line-height:1.35;}
.kv-line:last-child{border-bottom:0;} .kv-line b{font-family:var(--kv-head);font-weight:800;text-align:right;white-space:nowrap;}
.kv-line.low b{color:var(--kv-chilli);}
.kv-say{text-align:center;color:var(--kv-muted);margin:.4rem 0 .5rem;font-size:1.05rem;}
.kv-bubble-sm{width:fit-content;max-width:100%;margin:.4rem auto;background:var(--kv-turmeric-soft);border-radius:18px;padding:.55rem 1rem;font-size:1.12rem;font-weight:600;color:#4A3800;}

@media (max-width:900px){.kv-grid{grid-template-columns:repeat(3,minmax(0,1fr));}}
@media (max-width:640px){
  [data-testid="stMainBlockContainer"], .block-container{padding:.6rem .7rem 4rem!important;}
  .kv-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:.6rem;}
  .kv-grid .kv-card:last-child:nth-child(odd){grid-column:1/-1;}
  .kv-card .val{font-size:1.5rem;} .kv-hero h1{font-size:1.65rem;} .kv-hero{padding:1.1rem;}
  .kv-hero::after{background:linear-gradient(90deg,var(--kv-green-dark) 70%,rgba(8,76,57,.1) 100%);}
}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important;}}
</style>
"""


def inject() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
