"""WIREQ - Wire Quality Monitoring System | PT Surabaya Wire | Steel Wire Nail L10.
Peta kendali: Diagram Multivariat P / MP Chart (Cozzucoli, 2009), sesuai notebook Mp_Chart_Paku_L10_FINAL_revisi5.
Jalankan: streamlit run streamlit_app.py"""
import math, re, textwrap
import numpy as np, pandas as pd, plotly.graph_objects as go, streamlit as st
from scipy.stats import norm
import plotly.io as pio
 
st.set_page_config(page_title="WIREQ · Wire Quality Monitoring System", page_icon="🔩", layout="wide")
NAVY, INK, SLATE, AMBER, RED, GREEN, BLUE, SKY, TEAL, VIOLET = "#0B2545", "#0F172A", "#64748B", "#F59E0B", "#E11D48", "#059669", "#2563EB", "#60A5FA", "#0D9488", "#7C3AED"
FONT = "Inter, 'Segoe UI', Roboto, sans-serif"
CAT_COL = {"KTC": "#2563EB", "K-": "#F59E0B", "UC": "#0D9488", "BC": "#7C3AED"}
 
pio.templates["wireq"] = go.layout.Template(pio.templates["plotly_white"])
pio.templates["wireq"].layout.update(font=dict(family=FONT, size=12, color="#334155"), title=dict(font=dict(size=15, color=NAVY), x=0.01, xanchor="left"),
                                     colorway=[BLUE, AMBER, TEAL, VIOLET, RED], xaxis=dict(gridcolor="#EEF2F6", linecolor="#CBD5E1"), yaxis=dict(gridcolor="#EEF2F6", linecolor="#CBD5E1", zerolinecolor="#E2E8F0"),
                                     hoverlabel=dict(bgcolor="#fff", bordercolor="#CBD5E1", font=dict(family=FONT, color=INK)), plot_bgcolor="#fff", paper_bgcolor="#fff")
pio.templates.default = "wireq"
 
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html,body,.stApp,[data-testid="stMarkdownContainer"],button,input,textarea,select{font-family:Inter,'Segoe UI',Roboto,sans-serif}
.stApp{background:radial-gradient(1200px 500px at 85% -10%,rgba(37,99,235,.10),transparent 60%),radial-gradient(900px 400px at 0% 0%,rgba(13,148,136,.08),transparent 60%),#F4F7FB}
#MainMenu,footer,[data-testid="stToolbar"],[data-testid="stDecoration"]{visibility:hidden;height:0}
[data-testid="stHeader"]{background:transparent}
.block-container{padding-top:1.4rem;max-width:1320px}
.stApp h1,.stApp h2,.stApp h3{color:#0B2545}
[data-testid="stWidgetLabel"] *{color:#334155!important;font-weight:600;font-size:13px}
[data-testid="stMarkdownContainer"] p,[data-testid="stMarkdownContainer"] li,.stRadio label p,.stCheckbox label p{color:#0F172A}
[data-baseweb="select"]>div,[data-baseweb="input"]>div,[data-baseweb="base-input"],[data-baseweb="textarea"]{background:#fff!important;border-color:#CBD5E1!important;border-radius:10px!important}
[data-baseweb="select"] *,[data-baseweb="input"] input,[data-baseweb="textarea"] textarea{color:#0F172A!important}
[data-baseweb="textarea"] textarea{font-size:13.5px;line-height:1.55}
[data-testid="stExpander"]{background:#fff;border:1px solid #E2E8F0;border-radius:16px;box-shadow:0 1px 2px rgba(15,23,42,.04)}[data-testid="stExpander"] summary *{color:#0B2545!important;font-weight:600}
[data-testid="stFileUploaderDropzone"]{background:#fff;border:1.5px dashed #94A3B8;border-radius:12px}[data-testid="stFileUploaderDropzone"] *{color:#0F172A!important}
[data-testid="stPlotlyChart"]{background:#fff;border:1px solid #E2E8F0;border-radius:18px;padding:10px;box-shadow:0 1px 2px rgba(15,23,42,.04),0 8px 22px rgba(15,23,42,.05)}
[data-testid="stAlert"]{border-radius:12px}
[data-testid="stTabs"] [role="tablist"]{gap:6px;background:#E8EEF6;padding:5px;border-radius:12px;width:fit-content;max-width:100%;flex-wrap:wrap;border:0}
[data-testid="stTabs"] [role="tab"]{background:transparent;border-radius:9px;padding:7px 15px!important;height:auto;border:0}
[data-testid="stTabs"] [role="tab"] p{color:#475569!important;font-weight:600;font-size:13.5px}
[data-testid="stTabs"] [role="tab"][aria-selected="true"]{background:#fff;box-shadow:0 1px 4px rgba(15,23,42,.12)}[data-testid="stTabs"] [role="tab"][aria-selected="true"] p{color:#0B2545!important}
[data-testid="stTabs"] .react-aria-SelectionIndicator,[data-baseweb="tab-highlight"],[data-baseweb="tab-border"]{display:none!important}
[data-testid="stBaseButton-primary"]{background:linear-gradient(90deg,#0B2545,#1E3A8A 50%,#2563EB);border:0;color:#fff;font-weight:700;letter-spacing:1.5px;padding:.75rem 2.1rem;border-radius:12px;box-shadow:0 10px 24px rgba(37,99,235,.30);transition:transform .15s}
[data-testid="stBaseButton-primary"]:hover{transform:translateY(-1px)}[data-testid="stBaseButton-primary"] *{color:#fff!important}
[data-testid="stBaseButton-secondary"],[data-testid="stDownloadButton"] button{background:#fff;border:1px solid #CBD5E1;border-radius:10px;color:#0B2545;font-weight:600}
[data-testid="stBaseButton-secondary"] *,[data-testid="stDownloadButton"] button *{color:#0B2545!important}
[data-testid="stBaseButton-secondary"]:hover,[data-testid="stDownloadButton"] button:hover{border-color:#2563EB}
 
/* sidebar */
[data-testid="stSidebar"]{background:linear-gradient(180deg,#0B2545 0%,#10305A 55%,#1E3A8A 100%);border-right:0}
[data-testid="stSidebar"] *{color:#CBD5E1}
[data-testid="stSidebar"] div[role="radiogroup"]{gap:6px;width:100%}
[data-testid="stSidebar"] div[role="radiogroup"] label{display:flex!important;width:100%!important;background:transparent;border:1px solid rgba(255,255,255,.08);border-left:3px solid transparent;border-radius:10px;padding:11px 14px;transition:background .15s}
[data-testid="stSidebar"] div[role="radiogroup"] label:hover{background:rgba(255,255,255,.06)}
[data-testid="stSidebar"] [data-baseweb="radio"]>div:first-child,[data-testid="stSidebar"] [data-testid="stRadioOption"]>div>div:not([data-testid="stMarkdownContainer"]){display:none!important}
[data-testid="stSidebar"] div[role="radiogroup"] label [data-testid="stMarkdownContainer"] p{color:#CBD5E1!important;font-size:14px}
[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked){background:rgba(96,165,250,.16);border-color:rgba(96,165,250,.35);border-left-color:#F59E0B}
[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) [data-testid="stMarkdownContainer"] p{color:#fff!important;font-weight:700}
.sb-brand{display:flex;gap:12px;align-items:center;margin:4px 0 26px}
.sb-logo{width:46px;height:46px;border-radius:12px;background:linear-gradient(135deg,#F59E0B,#FBBF24);display:flex;align-items:center;justify-content:center;font-size:23px;box-shadow:0 6px 14px rgba(245,158,11,.35)}
.sb-name{font-size:23px;font-weight:800;letter-spacing:4px;color:#fff!important;line-height:1}.sb-sub{font-size:9px;letter-spacing:1.6px;color:#94A3B8!important;margin-top:4px}
.sb-h{font-size:10.5px;letter-spacing:2.2px;font-weight:700;margin:6px 0 10px;color:#94A3B8!important}
.sb-card{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.1);border-radius:12px;padding:14px 16px;margin-top:22px;font-size:12.5px;line-height:1.6}
.sb-card b{color:#fff!important}.sb-card .t{color:#FBBF24!important;font-size:10.5px;letter-spacing:1.2px;font-weight:700}
 
/* banner */
.banner{background:linear-gradient(120deg,#0B2545 0%,#1E3A8A 55%,#2563EB 100%);border-radius:22px;padding:24px 30px 20px;margin-bottom:12px;box-shadow:0 14px 32px rgba(30,58,138,.28);position:relative;overflow:hidden}
.banner:before{content:"";position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.05) 1px,transparent 1px);background-size:30px 30px;mask-image:linear-gradient(90deg,transparent 30%,#000)}
.banner:after{content:"";position:absolute;right:-80px;top:-90px;width:300px;height:300px;border-radius:50%;background:radial-gradient(circle,rgba(245,158,11,.30),transparent 70%)}
.banner>*{position:relative;z-index:1}
.banner .top{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px}
.banner .bt{font-size:25px;font-weight:800;color:#fff;letter-spacing:.3px}.banner .bs{color:#BFDBFE;font-size:13px;margin-top:2px}
.chip{display:inline-block;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.22);color:#fff;border-radius:999px;padding:7px 16px;margin-left:8px;font-weight:700;font-size:12.5px;letter-spacing:.6px}
.bstats{display:grid;grid-template-columns:repeat(auto-fit,minmax(125px,1fr));gap:10px;margin-top:18px}
.bstat{background:rgba(255,255,255,.09);border:1px solid rgba(255,255,255,.14);border-radius:14px;padding:10px 14px;backdrop-filter:blur(4px)}
.bstat .l{font-size:10.5px;letter-spacing:1.2px;color:#BFDBFE;text-transform:uppercase;font-weight:600}.bstat .v{font-size:19px;font-weight:800;color:#fff;margin-top:2px;font-variant-numeric:tabular-nums}
.cap{color:#475569;font-size:13px;line-height:1.6;margin:4px 0 10px}
 
/* tabel */
.tblwrap{overflow:auto;background:#fff;border:1px solid #E2E8F0;border-radius:16px;margin:10px 0;box-shadow:0 1px 2px rgba(15,23,42,.04)}
.tbl{border-collapse:collapse;width:100%;font-size:13px;color:#0F172A;font-variant-numeric:tabular-nums}
.tbl th{position:sticky;top:0;background:#F1F5F9;color:#475569;padding:10px 14px;text-align:left;font-size:11px;letter-spacing:.8px;text-transform:uppercase;border-bottom:1px solid #E2E8F0}
.tbl td{padding:9px 14px;border-bottom:1px solid #F1F5F9;color:#0F172A}.tbl tr:hover td{background:#F8FAFC}
.tbl tr.hl td{background:#FFF7E6;font-weight:600}
.badge{display:inline-block;border-radius:999px;padding:2px 10px;font-size:11.5px;font-weight:700;white-space:nowrap}
.b-ok{background:#D1FAE5;color:#047857}.b-up{background:#FFE4E6;color:#BE123C}.b-dn{background:#DBEAFE;color:#1D4ED8}.b-x{background:#F1F5F9;color:#64748B}
 
/* halaman panduan */
.hero{background:linear-gradient(120deg,#0B2545 0%,#1E3A8A 55%,#2563EB 100%);border-radius:24px;padding:54px 58px;color:#fff;position:relative;overflow:hidden;box-shadow:0 16px 36px rgba(30,58,138,.28)}
.hero:before{content:"";position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.05) 1px,transparent 1px);background-size:34px 34px;mask-image:linear-gradient(90deg,transparent,#000 70%)}
.hero:after{content:"";position:absolute;right:-90px;bottom:-120px;width:400px;height:400px;border-radius:50%;background:radial-gradient(circle,rgba(245,158,11,.32),transparent 70%)}
.hero>*{position:relative;z-index:1}.hero h1{font-size:60px;letter-spacing:10px;margin:14px 0 0;color:#fff;font-weight:800}
.hero .sub{letter-spacing:3px;font-size:12.5px;color:#FBBF24;margin-top:2px;font-weight:600}.hero .tag{font-size:22px;margin-top:22px;font-weight:600;color:#fff}
.hero p{max-width:740px;color:#DBEAFE;margin-top:10px;line-height:1.65}.pill{display:inline-block;border:1px solid rgba(255,255,255,.3);background:rgba(255,255,255,.08);border-radius:999px;padding:4px 14px;font-size:11.5px;letter-spacing:1.5px;font-weight:600}
.sec{display:flex;align-items:center;gap:12px;margin:36px 0 14px;font-size:19px;font-weight:700;color:#0B2545}
.sec .no{display:inline-flex;align-items:center;justify-content:center;min-width:32px;height:32px;border-radius:10px;background:linear-gradient(135deg,#0B2545,#2563EB);color:#FBBF24;font-size:14px;font-weight:800;box-shadow:0 4px 10px rgba(37,99,235,.25)}
.sec .sub2{font-size:12.5px;font-weight:500;color:#64748B;margin-left:2px}
.sec:after{content:"";flex:1;height:1px;background:linear-gradient(90deg,#CBD5E1,transparent)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px}
.card{background:#fff;border:1px solid #E2E8F0;border-radius:18px;padding:18px 20px;box-shadow:0 1px 2px rgba(15,23,42,.04);transition:box-shadow .2s,transform .2s}
.card:hover{box-shadow:0 12px 26px rgba(15,23,42,.08);transform:translateY(-2px)}
.card h4{margin:0 0 6px;color:#0B2545;font-size:15px;font-weight:700}.card p{margin:0;color:#475569;font-size:13.5px;line-height:1.55}
.step .no{display:inline-block;background:#FFF7E6;color:#B45309;border:1px solid #FDE68A;border-radius:6px;padding:2px 9px;font-size:11px;font-weight:800;letter-spacing:1px;margin-bottom:8px}
.kpi{background:#fff;border:1px solid #E2E8F0;border-radius:18px;padding:16px 18px;display:flex;gap:14px;align-items:flex-start;box-shadow:0 1px 2px rgba(15,23,42,.04)}
.kpi .ic{flex:0 0 42px;height:42px;border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:19px;background:color-mix(in srgb,var(--c) 14%,#fff)}
.kpi .l{font-size:11px;color:#64748B;letter-spacing:.9px;text-transform:uppercase;font-weight:600}
.kpi .v{font-size:23px;white-space:nowrap;font-weight:800;color:#0B2545;margin-top:2px;font-variant-numeric:tabular-nums;letter-spacing:-.3px;line-height:1.2}.kpi .v.sm{font-size:18px;padding-top:4px}
.kpi .s{font-size:12px;color:#64748B;margin-top:3px}.kpi .v small{font-size:13px;font-weight:600;color:#64748B;margin-left:3px}
.kpi>div:last-child{min-width:0}
.par{background:#fff;border:1px solid #E2E8F0;border-radius:18px;padding:6px 18px;box-shadow:0 1px 2px rgba(15,23,42,.04)}
.par .r{display:flex;justify-content:space-between;align-items:baseline;gap:10px;padding:11px 0;border-bottom:1px dashed #E2E8F0}.par .r:last-child{border-bottom:0}
.par .k{font-size:12.5px;color:#64748B}.par .k b{color:#0B2545;font-size:13.5px}.par .x{font-size:17px;font-weight:800;color:#0B2545;font-variant-numeric:tabular-nums;white-space:nowrap}
.par .h{font-size:11px;letter-spacing:1.3px;color:#2563EB;font-weight:700;padding:12px 0 4px;text-transform:uppercase}
.box{border-left:4px solid;border-radius:14px;padding:13px 18px;margin:8px 0;background:#fff;border-top:1px solid #E2E8F0;border-right:1px solid #E2E8F0;border-bottom:1px solid #E2E8F0;color:#1E293B;line-height:1.65;box-shadow:0 1px 2px rgba(15,23,42,.04)}
.formula{background:linear-gradient(90deg,#EFF6FF,#F8FAFC);border:1px solid #DBEAFE;border-radius:14px;padding:12px 18px;color:#1E3A8A;font-size:13px;margin:6px 0 14px;line-height:1.7}
</style>""", unsafe_allow_html=True)
 
FAKTOR = 4926 / 30; CAT = ["KTC", "K-", "UC", "BC"]; K = len(CAT); D_W = np.ones(K)   # bobot d_i = 1 (tanpa tingkat keparahan)
ALPHA = 0.0027                                                                          # peluang salah alarm (setara 3 sigma)
Z_SIDAK = norm.ppf((1 - ALPHA) ** (1 / (K + 1)))                                         # c = Φ⁻¹[(1−α)^(1/(k+1))] = 3,2685 (Cozzucoli Pers. 9 & 16)
AB = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
MON = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
MI = dict(jan=0, feb=1, mar=2, apr=3, mei=4, may=4, jun=5, jul=6, agu=7, aug=7, sep=8, okt=9, oct=9, nov=10, des=11, dec=11)
DEMO = [["Jan 2024",1,1142605,1806,0,1205,0],["Feb 2024",1,882406,1221,419,0,0],["Mar 2024",1,882329,677,0,0,0],["Apr 2024",1,598873,0,0,0,547],["Mei 2024",1,926591,3100,0,584,0],["Jun 2024",1,866858,622,0,789,0],["Jul 2024",1,1055019,0,670,688,0],["Agu 2024",1,1017862,568,0,1848,626],["Sep 2024",1,909643,1379,1128,598,0],["Okt 2024",1,1135519,636,0,1924,694],["Nov 2024",1,978176,0,1158,637,0],["Des 2024",1,876531,620,610,0,0],["Jan 2025",1,949057,1197,578,0,0],["Feb 2025",1,950099,0,0,1105,0],["Mar 2025",1,997630,0,0,0,536],["Apr 2025",1,772453,0,0,566,679],["Mei 2025",1,952963,0,0,1064,621],["Jun 2025",1,849628,0,0,0,1195],["Jul 2025",1,1168833,1800,647,511,0],["Agu 2025",1,1043728,2537,607,598,0],["Sep 2025",1,998330,1071,0,1294,0],["Nov 2025",2,1031962,596,0,1861,0],["Des 2025",2,784868,0,0,1170,0],["Jan 2026",2,259036,1839,623,559,0],["Feb 2026",2,244298,0,0,1270,0],["Mar 2026",2,227898,595,1185,0,0],["Apr 2026",2,310140,0,0,0,606],["Mei 2026",2,244093,2433,0,1178,0],["Jun 2026",2,248199,1680,1143,1651,0]]
PAGES = ["1 · User Guide", "2 · Quality Control Analysis"]
TABEL21 = [(691462, "1σ"), (308538, "2σ"), (66807, "3σ"), (6210, "4σ"), (233, "5σ"), (3.4, "6σ")]   # Tabel 2.1 DPMO → sigma
ST_OK, ST_UP, ST_DN = "Terkendali", "Di atas BKA", "Di bawah BKB"
 
FB_CAT = ["Man", "Machine", "Material", "Method", "Measurement", "Environment"]
FB_DEF = {"Man": ["Paham SOP kurang", "Setting beda-beda", "Training kurang", "Fokus operator kurang"],
          "Machine": ["Mesin sudah tua", "Komponen rusak", "Perawatan korektif", "Downtime perbaikan"],
          "Material": ["Struktur kawat beda", "Hasil tarik kurang", "Ganti supplier", "Suplai tak stabil"],
          "Method": ["Setting ulang", "Toleransi bawah", "Koordinasi lemah"],
          "Measurement": ["Pemeriksaan QC", "Interpretasi beda", "Standar kepala paku"],
          "Environment": ["Lembur produksi", "Pembersihan jarang", "Debu & kotoran"]}
FB_PROBLEM = "Cacat paku L10"
 
def fm(v, d=0): return f"{v:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
def f6(x): return fm(x, 6)
def H(x): st.markdown(x, unsafe_allow_html=True)
def sec(t, sub=""):
    m = re.match(r"([A-Z])\.\s*(.*)", t)
    H(f'<div class="sec"><span class="no">{m[1]}</span>{m[2]}' + (f'<span class="sub2">{sub}</span>' if sub else "") + "</div>" if m else f'<div class="sec">{t}</div>')
def card(t, p, cls=""): return f'<div class="card {cls}"><h4>{t}</h4><p>{p}</p></div>'
def box(t, color): H(f'<div class="box" style="border-left-color:{color}">{re.sub(r"[*][*](.+?)[*][*]", r"<b>\1</b>", t)}</div>')
def capt(t): H('<div class="cap">' + str(t).replace("<", "&lt;").replace(">", "&gt;") + "</div>")
def tbl(df, fmt=None, hl=None, h=300):
    """fmt: {kolom: fungsi format}."""
    fmt = fmt or {}; head = "".join(f"<th>{c}</th>" for c in df.columns); rows = ""
    for _, r in df.iterrows():
        rows += f'<tr{" class=hl" if hl and hl(r) else ""}>' + "".join(f"<td>{fmt[c](r[c]) if c in fmt else r[c]}</td>" for c in df.columns) + "</tr>"
    H(f'<div class="tblwrap" style="max-height:{h}px"><table class="tbl"><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>')
def kpi(l, v, s="", c=BLUE, ic="•", small=False): return f'<div class="kpi" style="--c:{c}"><div class="ic">{ic}</div><div><div class="l">{l}</div><div class="v{" sm" if small else ""}">{v}</div><div class="s">{s}&nbsp;</div></div></div>'
def badge(s): return f'<span class="badge {"b-ok" if s == ST_OK else "b-up" if s == ST_UP else "b-dn" if s == ST_DN else "b-x"}">{s}</span>'
 
def pn(v):
    if pd.isna(v): return None
    if hasattr(v, "month") and hasattr(v, "year"): return f"{AB[v.month - 1]} {v.year}"
    s = str(v).strip().lower(); m = re.match(r"(\d{4})-(\d{1,2})", s)
    if m and 1 <= int(m[2]) <= 12: return f"{AB[int(m[2]) - 1]} {m[1]}"
    m = re.search(r"([a-z]{3})[a-z]*\.?\s*[-/]?\s*'?(\d{4})", s)
    return f"{AB[MI[m[1]]]} {m[2]}" if m and m[1] in MI else None
 
def normalize(raw):
    err, warn = [], []
    def key(pat):
        return next((c for c in raw.columns if re.match(pat, re.sub(r"[\s_]", "", str(c).lower()))), None)
    cp, cs, cn, cf = key(r"(periode|tanggal|date|bulan|period)"), key(r"(subgroup|subgrup|nosub|nomor)"), key(r"(produksi|sampel|ukuran|n$)"), key(r"(fase|phase)")
    ck = {c: key(p) for c, p in zip(CAT, [r"ktc", r"k[-−–]", r"uc", r"bc"])}
    if cp is None: err.append("Kolom periode/tanggal tidak ditemukan (contoh nama kolom: Periode, Tanggal).")
    if cn is None: err.append("Kolom jumlah produksi tidak ditemukan (contoh: Produksi).")
    if not all(ck.values()): err.append("MP Chart memerlukan jumlah cacat per kategori: kolom KTC, K-, UC, dan BC.")
    if err: return None, err, warn
    df = pd.DataFrame({"Periode": raw[cp].map(pn), "n": pd.to_numeric(raw[cn], errors="coerce")})
    df["Subgroup"] = pd.to_numeric(raw[cs], errors="coerce") if cs else np.nan
    for c in CAT: df[c] = pd.to_numeric(raw[ck[c]], errors="coerce").fillna(0)
    df["d"] = df[CAT].sum(axis=1)
    df["Fase"] = raw[cf].map(lambda v: 2 if re.search(r"2|ii", str(v), re.I) else 1) if cf else 1
    bad = df.Periode.isna() | ~(df.n > 0)
    if bad.any(): warn.append(f"{int(bad.sum())} baris dilewati (periode tidak terbaca atau produksi ≤ 0).")
    df = df[~bad]; wrong = (df.d > df.n) | (df[CAT] < 0).any(axis=1)
    if wrong.any(): warn.append(f"{int(wrong.sum())} baris dilewati (cacat negatif atau lebih besar dari produksi).")
    df = df[~wrong]
    if (df.Fase == 1).sum() < 6: return None, [f"Data Fase I valid hanya {(df.Fase == 1).sum()} subgrup; minimal 6 diperlukan."], warn
    df["y"] = df.Periode.str[4:].astype(int); df["m"] = df.Periode.str[:3].map(AB.index)
    df["Subgroup"] = df.Subgroup.fillna(df.groupby("Periode").cumcount() + 1)
    df = df.sort_values(["y", "m", "Subgroup"]).reset_index(drop=True)
    df["Label"] = np.where(df.duplicated("Periode", keep=False), df.Periode + " #" + df.Subgroup.astype(int).astype(str), df.Periode)
    return df, err, warn
 
def mpchart(df, revise=True):
    """Diagram Multivariat P (Cozzucoli, 2009), sama dengan notebook:
    p̂ᵢⱼ = Cᵢⱼ/Tⱼ · δ̂ⱼ = Σ dᵢ p̂ᵢⱼ · p̄ᵢ = (1/m) Σⱼ p̂ᵢⱼ · GT = Σ dᵢ p̄ᵢ · BKA/BKB = GT ± c √{(1/n)[Σ dᵢ² p̄ᵢ − (Σ dᵢ p̄ᵢ)²]}
    n = ⌈5 / min p̄ᵢ⌉ dari seluruh subgrup Fase I (Cochran) · c = z Šidák · Fase I dipetakan ulang sampai terkendali · Fase II memakai batas Fase I final."""
    Pm = df[CAT].div(df.n, axis=0).to_numpy(); delta = Pm @ D_W; lab = df.Label.to_numpy()
    f1 = (df.Fase == 1).to_numpy()
    pb0 = Pm[f1].mean(axis=0); pos = pb0[pb0 > 0]
    n = int(math.ceil(5 / pos.min())) if len(pos) else 1
    def lim(mask):
        pb = Pm[mask].mean(axis=0); GT = float(D_W @ pb); s2 = float((D_W ** 2) @ pb); var = s2 - GT ** 2; h = Z_SIDAK * math.sqrt(max(var, 0) / n)
        return dict(pb=pb, GT=GT, s2=s2, var=var, h=h, BKA=GT + h, BKB=GT - h, m=int(mask.sum()))
    keep = f1.copy(); steps = []
    for no in range(1, 15):
        b = lim(keep); idx = np.where(keep)[0]; v = delta[idx]; up, dn = v > b["BKA"], v < b["BKB"]; ooc = up | dn
        steps.append(dict(no=no, b=b, idx=idx, up=up, dn=dn, out=list(lab[idx][ooc])))
        if not ooc.any() or not revise or keep.sum() - ooc.sum() < 5: break
        keep[idx[ooc]] = False
    F = steps[-1]["b"]; final_ok = not (steps[-1]["up"].any() or steps[-1]["dn"].any())
    status = np.where(delta > F["BKA"], ST_UP, np.where(delta < F["BKB"], ST_DN, ST_OK))
    removed = [x for s in steps[:-1] for x in s["out"]]; rem_note = {}
    for s in steps[:-1]:                                                       # status titik yang dikeluarkan = status pada pemetaan saat dikeluarkan
        for i, u_, d_ in zip(s["idx"], s["up"], s["dn"]):
            if u_ or d_: status[i] = ST_UP if u_ else ST_DN; rem_note[lab[i]] = f"dikeluarkan pada pemetaan ke-{s['no']}"
    contrib = pd.DataFrame(D_W * (Pm - F["pb"]), columns=CAT, index=df.index)   # kontribusi dᵢ(p̂ᵢⱼ − p̄ᵢ) per kategori
    return dict(P=Pm, delta=delta, n=n, pb0=pb0, z=Z_SIDAK, steps=steps, F=F, final_ok=final_ok, status=status, removed=removed, rem_note=rem_note, contrib=contrib)
 
def sigma_of(dpo): return norm.ppf(1 - dpo) + 1.5 if 0 < dpo < 1 else float("nan")
def kelas_tabel21(dpmo):
    if dpmo > TABEL21[0][0]: return "di bawah 1σ"
    for (hi, a), (lo, b_) in zip(TABEL21[:-1], TABEL21[1:]):
        if lo < dpmo <= hi: return f"di antara {a} dan {b_}"
    return "6σ atau lebih"
def capability(d, n):
    """DPU = cacat / unit diperiksa; DPO = DPU / k (k = 4 jenis cacat); DPMO = DPO × 10⁶; level sigma = Φ⁻¹(1 − DPO) + 1,5."""
    dpu = d / n; dpo = dpu / K; dpmo = dpo * 1e6
    return dict(dpu=dpu, dpo=dpo, dpmo=dpmo, sigma=sigma_of(dpo), kelas=kelas_tabel21(dpmo))
 
def mp_fig(labels, y, F, phase=None, sel=None, title="", height=440, st_map=None):
    """Grafik MP Chart: δ̂ⱼ dengan BKA, GT, BKB; titik di luar batas ditandai."""
    labels = list(labels); y = np.asarray(y, float); up, dn = y > F["BKA"], y < F["BKB"]
    rem = np.zeros(len(y), bool)
    if st_map:                                                                 # titik Fase I yang dikeluarkan: warna sesuai status saat dikeluarkan
        for i, l in enumerate(labels):
            if l in st_map: rem[i] = True; up[i], dn[i] = st_map[l] == ST_UP, st_map[l] == ST_DN
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=labels + labels[::-1], y=[F["BKA"]] * len(labels) + [max(F["BKB"], 0)] * len(labels), fill="toself", fillcolor="rgba(5,150,105,.07)", line=dict(width=0), hoverinfo="skip", showlegend=False))
    if phase is not None:
        ph = np.asarray(phase); i1, i2 = np.where(ph == 1)[0], np.where(ph == 2)[0]
        if len(i2):
            fig.add_vrect(x0=i2[0] - 0.5, x1=i2[-1] + 0.5, fillcolor="rgba(96,165,250,.12)", line_width=0, layer="below")
            fig.add_annotation(x=labels[i2[0]], y=1.0, yref="paper", text="<b>FASE II</b>", showarrow=False, xanchor="left", yanchor="top", xshift=-6, font=dict(color=BLUE, size=11))
        if len(i1) and len(i2): fig.add_annotation(x=labels[i1[0]], y=1.0, yref="paper", text="<b>FASE I</b>", showarrow=False, xanchor="left", yanchor="top", font=dict(color=SLATE, size=11))
    for nm, val, col, dsh in [("BKA", F["BKA"], RED, "dash"), ("GT", F["GT"], GREEN, "solid"), ("BKB", F["BKB"], RED, "dash")]:
        fig.add_trace(go.Scatter(x=[labels[0], labels[-1]], y=[val, val], mode="lines", name=f"{nm} = {f6(val)}", line=dict(color=col, dash=dsh, width=1.8), hoverinfo="skip"))
    col = np.where(up, RED, np.where(dn, BLUE, NAVY)); sym = np.where(up | dn, "diamond", "circle")
    st_ = np.where(up, ST_UP, np.where(dn, ST_DN, ST_OK))
    fig.add_trace(go.Scatter(x=labels, y=y, name="δ̂ⱼ", mode="lines+markers", line=dict(color="#94A3B8", width=1.4, dash="dot"),
                             marker=dict(size=np.where(up | dn, 12, 9), color=col, symbol=sym, line=dict(color="#fff", width=1.5)), customdata=st_,
                             hovertemplate="<b>%{x}</b><br>δ̂ = %{y:.6f}<br>%{customdata}<extra></extra>"))
    if rem.any(): fig.add_trace(go.Scatter(x=np.array(labels)[rem], y=y[rem], mode="markers", name="Dikeluarkan dari Fase I", hoverinfo="skip", marker=dict(size=17, symbol="circle-open", color=SLATE, line=dict(width=1.5))))
    if sel is not None and len(sel):
        s_ = [i for i, l in enumerate(labels) if l in set(sel)]
        if s_: fig.add_trace(go.Scatter(x=[labels[i] for i in s_], y=y[s_], mode="markers", name="Periode terpilih", hoverinfo="skip", marker=dict(size=22, symbol="circle-open", color=AMBER, line=dict(width=3))))
    fig.update_layout(title=title, height=height, margin=dict(l=70, r=20, t=60 if title else 30, b=40), xaxis=dict(type="category", tickangle=-55), yaxis=dict(title="δ̂ⱼ", tickformat=".4f"),
                      legend=dict(orientation="h", yanchor="top", y=-0.28, x=0), separators=",.")
    return fig
 
def fishbone_fig(problem, causes):
    """Gambar diagram fishbone (Ishikawa): 3 tulang atas, 3 tulang bawah, kepala ikan di kanan."""
    f = go.Figure(); shapes = []; ann = []; LN = dict(color=NAVY, width=3); TW = dict(color="#64748B", width=1.4)
    joints = [3.2, 6.6, 10.0]; H_, DX = 4.0, 1.6
    shapes.append(dict(type="line", x0=-0.3, y0=0, x1=11.6, y1=0, line=LN))
    ann.append(dict(x=11.75, y=0, ax=11.3, ay=0, xref="x", yref="y", axref="x", ayref="y", text="", showarrow=True, arrowhead=2, arrowsize=1.2, arrowwidth=3, arrowcolor=NAVY))
    head = "<br>".join(textwrap.wrap(problem.strip() or "Masalah utama", 18)) or "Masalah utama"
    ann.append(dict(x=11.85, y=0, text=f"<b>{head}</b>", showarrow=False, xanchor="left", font=dict(size=15, color="#fff"), bgcolor=NAVY, bordercolor=AMBER, borderwidth=2, borderpad=10))
    pal = [BLUE, TEAL, VIOLET, "#D97706", "#DB2777", "#0891B2"]
    for i, cat in enumerate(FB_CAT):
        xj = joints[i % 3]; sgn = 1 if i < 3 else -1; xt = xj - DX
        shapes.append(dict(type="line", x0=xt, y0=sgn * H_, x1=xj, y1=0, line=LN))
        ann.append(dict(x=xt, y=sgn * (H_ + 0.5), text=f"<b>{cat}</b>", showarrow=False, font=dict(size=13, color="#fff"), bgcolor=pal[i], borderpad=6))
        items = [c for c in causes.get(cat, []) if c.strip()]; m = len(items)
        if not m: continue
        fs = 12 if m <= 5 else 11 if m <= 7 else 10
        for k, txt in enumerate(items):
            yk = H_ * 0.92 * ((m - k) if sgn > 0 else -(k + 1)) / (m + 1)
            xb = xj - DX * abs(yk) / H_
            shapes.append(dict(type="line", x0=xb - 0.45, y0=yk, x1=xb, y1=yk, line=TW))
            ann.append(dict(x=xb - 0.5, y=yk, text=txt.strip(), showarrow=False, xanchor="right", font=dict(size=fs, color=INK)))
    f.update_layout(shapes=shapes, annotations=ann, height=580, showlegend=False, margin=dict(l=10, r=10, t=50, b=10), title=dict(text="Diagram Fishbone (Sebab-Akibat)"),
                    xaxis=dict(range=[-1.8, 15.0], visible=False, fixedrange=True), yaxis=dict(range=[-H_ - 1.0, H_ + 1.0], visible=False, fixedrange=True))
    return f
 
def fb_reset():
    st.session_state["fb_problem"] = FB_PROBLEM
    for c in FB_CAT: st.session_state[f"fb_{c}"] = "\n".join(FB_DEF[c])
def fb_clear():
    st.session_state["fb_problem"] = ""
    for c in FB_CAT: st.session_state[f"fb_{c}"] = ""
 
# ================================================================= sidebar
st.session_state.setdefault("page", PAGES[0])
st.sidebar.markdown('<div class="sb-brand"><div class="sb-logo">🔩</div><div><div class="sb-name">WIREQ</div><div class="sb-sub">WIRE QUALITY MONITORING SYSTEM</div></div></div><div class="sb-h">MENU</div>', unsafe_allow_html=True)
page = st.sidebar.radio("Navigasi", PAGES, key="page", label_visibility="collapsed")
st.sidebar.markdown(f'<div class="sb-card"><div class="t">PERUSAHAAN</div><b>PT Surabaya Wire</b><br>Steel Wire Nail L10<br><br><div class="t">PETA KENDALI</div>Diagram Multivariat P (MP Chart), Cozzucoli (2009)<br>α = 0,0027 · c = z Šidák {fm(Z_SIDAK, 4)}<br><br><div class="t">KAPABILITAS</div>DPMO & level sigma</div>', unsafe_allow_html=True)
 
# ================================================================= PAGE 1
if page == PAGES[0]:
    H('<div class="hero"><span class="pill">STEEL WIRE NAIL · L10</span><h1>WIREQ</h1><div class="sub">WIRE QUALITY MONITORING SYSTEM</div>'
      '<div class="tag">Monitor Quality. Control Process. Improve Performance.</div>'
      '<p>Sistem monitoring kualitas produksi paku kawat baja L10 di PT Surabaya Wire. Pantau kestabilan proses dengan Diagram Multivariat P (MP Chart) untuk empat jenis cacat sekaligus, ukur kapabilitas proses dengan DPMO dan level sigma, lalu telusuri penyebab cacat dengan diagram fishbone.</p></div>')
    sec("A. About the Dashboard")
    H('<div class="grid">' + "".join(card(t, p) for t, p in [("📈 Memantau Kualitas", "Melihat jumlah produksi, cacat, dan produk baik tiap periode."), ("🧮 MP Chart", "Memantau empat jenis cacat (KTC, K-, UC, BC) dalam satu peta kendali."), ("🎯 Kapabilitas Proses", "Mengukur kemampuan proses dengan DPMO dan level sigma."), ("🐟 Analisis Penyebab", "Menyusun penyebab cacat per kategori 6M dalam diagram fishbone."), ("🧭 Dukungan Keputusan", "Memberi dasar data untuk tindak lanjut pengendalian kualitas bersama QC.")]) + "</div>")
    sec("B. Understanding the Analysis")
    a, b = st.columns([1.05, 1])
    with a:
        H('<div class="grid" style="grid-template-columns:1fr 1fr">' + "".join(card(t, p) for t, p in [
            ("Statistik δ̂ⱼ", "δ̂ⱼ = Σ dᵢ p̂ᵢⱼ dengan p̂ᵢⱼ = Cᵢⱼ / Tⱼ dan bobot dᵢ = 1 untuk KTC, K-, UC, BC."),
            ("Garis Tengah (GT)", "GT = Σ dᵢ p̄ᵢ, dengan p̄ᵢ rata-rata proporsi cacat kategori i pada Fase I."),
            ("BKA & BKB", "GT ± c √{(1/n)[Σ dᵢ² p̄ᵢ − (Σ dᵢ p̄ᵢ)²]}, c = z Šidák = Φ⁻¹[(1−α)^(1/(k+1))]."),
            ("Ukuran sampel n", "n = ⌈5 / p̄ᵢ terkecil⌉ (Cochran), sama untuk setiap subgrup."),
            ("Fase I & Fase II", "Fase I dipetakan ulang sampai terkendali; batas finalnya dipakai untuk memantau Fase II."),
            ("DPMO & Level Sigma", "DPMO = DPU ÷ 4 × 10⁶; level sigma = Φ⁻¹(1 − DPO) + 1,5 (Tabel 2.1).")]) + "</div>")
    with b:
        ys = np.array([2.0, 2.2, 1.9, 2.1, 1.8, 2.3, 2.0, 3.4, 2.1, 1.9, 2.2, 2.0, 0.6, 2.1]) / 1000
        st.plotly_chart(mp_fig([str(i) for i in range(1, 15)], ys, dict(BKA=0.0030, GT=0.0020, BKB=0.0009), title="Ilustrasi cara membaca MP Chart (data contoh)", height=420), width="stretch", theme=None)
    sec("C. How to Use WIREQ")
    H('<div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(180px,1fr))">' + "".join(card(f'<span class="no">STEP {i:02d}</span><br>{t}', p, "step") for i, (t, p) in enumerate([
        ("Upload Data", "Pakai data contoh, unggah Excel/CSV, atau isi manual (Periode, Fase, Produksi, KTC, K-, UC, BC)."), ("Select Period", "Pilih bulan dan tahun yang akan dianalisis."),
        ("Evaluate Stability", "Baca MP Chart Fase I dan Fase II: apakah δ̂ⱼ berada di antara BKB dan BKA."), ("Measure Capability", "Lihat DPMO dan level sigma periode terpilih."),
        ("Find Root Cause", "Isi diagram fishbone, lalu tindak lanjuti bersama QC dan lapangan.")], 1)) + "</div>")
    st.write(""); st.button("START ANALYSIS  →", type="primary", on_click=lambda: st.session_state.update(page=PAGES[1]))
    st.stop()
 
# ================================================================= PAGE 2
bn = st.empty()
with st.expander("📂  Sumber data", expanded=False):
    dc = st.columns([1.4, 1])
    src = dc[0].radio("Sumber data", ["Dataset contoh (data notebook L10)", "Upload Excel / CSV", "Input manual"], horizontal=True)
    unit = dc[1].radio("Satuan data produksi & cacat", ["kg (dikonversi 164,2 biji/kg)", "biji / unit"], horizontal=True, index=0 if src.startswith("Dataset") else 1, key="u" + src)
    raw = None
    if src.startswith("Dataset"):
        raw = pd.DataFrame(DEMO, columns=["Periode", "Fase", "Produksi"] + CAT); raw["Subgroup"] = range(1, len(raw) + 1)
    elif src.startswith("Upload"):
        up = st.file_uploader("File data (.xlsx / .csv)", type=["xlsx", "xls", "csv"])
        capt("Kolom wajib: Periode/Tanggal, Produksi, KTC, K-, UC, BC. Opsional: Fase (1 = Fase I, 2 = Fase II), Subgroup. Tanpa kolom Fase, seluruh data dianggap Fase I.")
        if up is not None:
            try: raw = pd.read_csv(up) if up.name.lower().endswith(".csv") else pd.read_excel(up)
            except Exception as e: st.error(f"File tidak dapat dibaca: {e}")
    else:
        tpl = pd.DataFrame({"Periode": pd.Series([None] * 8, dtype="object"), "Fase": pd.Series([1.0] * 8, dtype="float"), "Produksi": pd.Series([None] * 8, dtype="float"), **{c: pd.Series([None] * 8, dtype="float") for c in CAT}})
        capt("Isi tabel (contoh periode: Jan 2024; Fase 1 atau 2). Tambah baris dengan baris kosong paling bawah. Minimal 6 subgrup Fase I.")
        raw = st.data_editor(tpl, num_rows="dynamic", width="stretch", key="manual")
if raw is None:
    st.info("Pilih atau unggah data untuk memulai analisis (buka panel Sumber data)."); st.stop()
df, errs, warns = normalize(raw)
for w in warns: st.warning(w)
if errs:
    for e in errs: st.error(e)
    st.stop()
f = FAKTOR if unit.startswith("kg") else 1.0
df["N"] = df.n * f; df["D"] = df.d * f
uni = "kg" if unit.startswith("kg") else "unit"
 
c = st.columns([1, 1, 1, 1.6], vertical_alignment="bottom"); years = sorted(df.y.unique())
yr = c[0].selectbox("Tahun produksi", years, index=years.index(2024) if 2024 in years else 0)
mo = c[1].selectbox("Bulan produksi", range(12), format_func=lambda i: MON[i])
rng = c[2].selectbox("Rentang grafik", ["Seluruh periode", "Tahun terpilih"])
revise = c[3].toggle("Pemetaan ulang Fase I sampai terkendali", value=True, help="Titik Fase I di luar batas dikeluarkan lalu batas dihitung ulang (sesuai notebook). Batas final dipakai untuk Fase II.")
M = mpchart(df, revise); F = M["F"]
df["delta"] = M["delta"]; df["Status"] = M["status"]
cap_rows = [capability(r.D, r.N) for r in df.itertuples()]
df["DPMO"] = [r["dpmo"] for r in cap_rows]; df["Sigma"] = [r["sigma"] for r in cap_rows]
sm = df[(df.y == yr) & (df.m == mo)]; period = f"{AB[mo]} {yr}"
_bad = sm[sm.Status != ST_OK]; _st = ("NO DATA", "#64748B") if not len(sm) else ("● IN CONTROL", "#059669") if _bad.empty else ("● OUT OF CONTROL", "#E11D48")
n2 = df[df.Fase == 2]
bstats = [("n (Cochran)", fm(M["n"])), ("c = z Šidák", fm(M["z"], 4)), ("GT", f6(F["GT"])), ("BKA", f6(F["BKA"])), ("BKB", f6(F["BKB"]))] + ([("Fase II di luar batas", f"{(n2.Status != ST_OK).sum()} dari {len(n2)}")] if len(n2) else [])
bn.markdown(f'<div class="banner"><div class="top"><div><div class="bt">Quality Control Analysis</div><div class="bs">WIREQ · Steel Wire Nail L10 · PT Surabaya Wire · Diagram Multivariat P (Cozzucoli, 2009)</div></div>'
            f'<div><span class="chip">📅 {MON[mo]} {yr}</span><span class="chip" style="background:{_st[1]};border-color:{_st[1]}">{_st[0]}</span></div></div>'
            '<div class="bstats">' + "".join(f'<div class="bstat"><div class="l">{l}</div><div class="v">{v}</div></div>' for l, v in bstats) + '</div></div>', unsafe_allow_html=True)
 
sec(f"A. Production Overview — {MON[mo]} {yr}")
if len(sm):
    T, Dd = sm.n.sum(), sm.d.sum(); us = f" <small>{uni}</small>" if uni == "kg" else ""; dl = float(sm.delta.mean())
    H('<div class="grid">' + kpi("Total Production", f"{fm(T)}{us}", f"≈ {fm(sm.N.sum())} biji" if uni == "kg" else "unit diperiksa", BLUE, "🏭") + kpi("Total Defect", f"{fm(Dd)}{us}", "KTC + K- + UC + BC", RED, "⚠️")
      + kpi("Good Products", f"{fm(T - Dd)}{us}", f"{fm((T - Dd) / T * 100, 3)} % sesuai standar", GREEN, "✅") + kpi("Statistik δ̂ⱼ", f6(dl), f"GT {f6(F['GT'])} · BKA {f6(F['BKA'])}", AMBER, "📍") + "</div>")
    cats = sm[CAT].sum(); tot_c = cats.sum()
    if tot_c > 0:
        bar = "".join(f'<div title="{k_}" style="width:{v_ / tot_c * 100:.2f}%;background:{CAT_COL[k_]}"></div>' for k_, v_ in cats.items() if v_ > 0)
        leg = " ".join(f'<span style="margin-right:14px"><span style="display:inline-block;width:10px;height:10px;border-radius:3px;background:{CAT_COL[k_]};margin-right:6px"></span><b>{k_}</b> {fm(v_ / tot_c * 100, 1)}%</span>' for k_, v_ in cats.sort_values(ascending=False).items() if v_ > 0)
        H(f'<div class="box" style="border-left-color:{BLUE};margin-top:12px"><div style="font-size:12px;letter-spacing:.8px;color:#64748B;font-weight:600;margin-bottom:8px">KOMPOSISI CACAT {period.upper()}</div>'
          f'<div style="display:flex;height:12px;border-radius:999px;overflow:hidden;background:#F1F5F9;margin-bottom:10px">{bar}</div><div style="font-size:13px">{leg}</div></div>')
else: st.warning(f"Tidak ada data untuk {MON[mo]} {yr}.")
 
# ----------------------------------------------------------------- B. MP Chart
sec("B. Statistical Process Control — Diagram Multivariat P", "Cozzucoli (2009)")
H(f'<div class="formula">p̂ᵢⱼ = Cᵢⱼ / Tⱼ &nbsp;·&nbsp; δ̂ⱼ = Σ dᵢ p̂ᵢⱼ (dᵢ = 1; i = KTC, K-, UC, BC) &nbsp;·&nbsp; GT = Σ dᵢ p̄ᵢ &nbsp;·&nbsp; BKA/BKB = GT ± c √{{(1/n) [Σ dᵢ² p̄ᵢ − (Σ dᵢ p̄ᵢ)²]}}<br>'
  f'n = ⌈5 / p̄ᵢ terkecil⌉ = <b>{fm(M["n"])}</b> &nbsp;·&nbsp; c = Φ⁻¹[(1 − α)^(1/(k+1))] = <b>{fm(M["z"], 4)}</b> (α = 0,0027; k + 1 = 5 kategori, D₀ berbobot 0)</div>')
v = df if rng == "Seluruh periode" else df[df.y == yr]
mc = st.columns([2.35, 1])
with mc[0]:
    last = M["steps"][-1]
    tabs = st.tabs(["Fase I & II (batas final)"] + [f"Fase I · Pemetaan ke-{s['no']}" + (" (final)" if s is last else "") for s in M["steps"]] + (["Fase II"] if len(n2) else []))
    with tabs[0]:
        if len(v): st.plotly_chart(mp_fig(v.Label, v.delta, F, phase=v.Fase.to_numpy(), sel=sm.Label, st_map={l: s_ for l, s_ in zip(df.Label, df.Status) if l in M["rem_note"]}), width="stretch", theme=None)
        capt("Titik bulat navy = terkendali, belah ketupat merah = di atas BKA, belah ketupat biru = di bawah BKB, lingkaran abu-abu = titik Fase I yang dikeluarkan (statusnya mengikuti pemetaan saat dikeluarkan). Pita hijau = daerah antara BKB dan BKA final.")
    for t_, s in zip(tabs[1:1 + len(M["steps"])], M["steps"]):
        with t_:
            st.plotly_chart(mp_fig(df.Label.to_numpy()[s["idx"]], M["delta"][s["idx"]], s["b"], sel=sm.Label), width="stretch", theme=None)
            capt(f"Pemetaan ke-{s['no']}: m = {s['b']['m']} subgrup · GT = {f6(s['b']['GT'])} · BKA = {f6(s['b']['BKA'])} · BKB = {f6(s['b']['BKB'])} · "
                 + ((f"di luar batas: {', '.join(s['out'])}" + (" (dikeluarkan, lalu batas dihitung ulang)." if s is not last else ".")) if s["out"] else "seluruh titik terkendali, batas ini menjadi batas Fase I final."))
    if len(n2):
        with tabs[-1]:
            st.plotly_chart(mp_fig(n2.Label, n2.delta, F, sel=sm.Label), width="stretch", theme=None)
            capt(f"Fase II memakai batas Fase I final (tidak dihitung ulang): {(n2.Status == ST_UP).sum()} dari {len(n2)} titik di atas BKA, {(n2.Status == ST_DN).sum()} di bawah BKB.")
with mc[1]:
    H('<div class="par"><div class="h">Parameter</div>'
      + "".join(f'<div class="r"><div class="k">{k_}</div><div class="x">{x_}</div></div>' for k_, x_ in [("<b>n</b> per subgrup", fm(M["n"])), ("<b>c</b> = z Šidák", fm(M["z"], 4)), ("<b>α</b>", "0,0027"), ("<b>m</b> Fase I dipakai", f"{F['m']} dari {int((df.Fase == 1).sum())}")])
      + '<div class="h">Batas Fase I final</div>'
      + "".join(f'<div class="r"><div class="k"><b>{k_}</b></div><div class="x" style="color:{c_}">{f6(x_)}</div></div>' for k_, x_, c_ in [("BKA", F["BKA"], RED), ("GT", F["GT"], GREEN), ("BKB", F["BKB"], RED)])
      + ('<div class="h">Dikeluarkan dari Fase I</div><div class="r"><div class="k" style="line-height:1.7">' + ", ".join(M["removed"]) + "</div></div>" if M["removed"] else "")
      + "</div>")
    if not M["final_ok"]: capt("Catatan: masih ada titik Fase I di luar batas final " + ("karena pemetaan ulang dimatikan." if not revise else "karena subgrup tersisa terlalu sedikit untuk dipetakan ulang."))
 
with st.expander("Ringkasan tiap pemetaan Fase I dan p̄ᵢ per kategori"):
    rw = pd.DataFrame([(s["no"], s["b"]["m"], s["b"]["GT"], s["b"]["BKA"], s["b"]["BKB"], ", ".join(s["out"]) if (s["out"] and s is not last) else "-") for s in M["steps"]], columns=["Pemetaan ke-", "Jumlah subgrup", "GT", "BKA", "BKB", "Dikeluarkan"])
    tbl(rw, {"GT": f6, "BKA": f6, "BKB": f6}, h=200)
    pbt = pd.DataFrame({"Kategori": CAT, "p̄ᵢ seluruh Fase I": M["pb0"], "n × p̄ᵢ": M["n"] * M["pb0"], "p̄ᵢ Fase I final": F["pb"]})
    tbl(pbt, {"p̄ᵢ seluruh Fase I": lambda x: fm(x, 8), "n × p̄ᵢ": lambda x: fm(x, 2), "p̄ᵢ Fase I final": lambda x: fm(x, 8)}, h=220)
    capt(f"Batas final: Σ dᵢ² p̄ᵢ − (Σ dᵢ p̄ᵢ)² = {fm(F['var'], 8)} · c √(·/n) = {fm(F['h'], 8)}. n dihitung dari p̄ᵢ seluruh subgrup Fase I sebelum pemetaan ulang, sehingga n·p̄ᵢ ≥ 5 untuk semua kategori.")
 
tb = v[["Label", "Fase", "n", "d", "delta", "Status"]].copy()
con = M["contrib"].loc[tb.index]
tb["Penyumbang utama"] = np.where(tb.Status != ST_OK, con.idxmax(axis=1), "-")
tb["Catatan"] = tb.Label.map(M["rem_note"]).fillna("")
tbh = tb.rename(columns={"Label": "Periode", "n": f"Produksi ({uni})", "d": f"Cacat ({uni})", "delta": "δ̂ⱼ"}).assign(Fase=lambda x: x.Fase.map({1: "I", 2: "II"}))
tbl(tbh, {f"Produksi ({uni})": fm, f"Cacat ({uni})": fm, "δ̂ⱼ": f6, "Status": badge}, lambda r: r["Periode"] in set(sm.Label), 340)
st.download_button("⬇ Unduh hasil MP Chart (CSV)", tb.assign(BKA=F["BKA"], GT=F["GT"], BKB=F["BKB"]).to_csv(index=False).encode("utf-8"), "wireq_hasil_mpchart.csv", "text/csv")
 
# ----------------------------------------------------------------- C. Kapabilitas proses (DPMO)
sec("C. Process Capability — DPMO & Level Sigma")
H(f'<div class="formula">DPU = total cacat ÷ unit diperiksa &nbsp;·&nbsp; DPO = DPU ÷ {K} (opportunity: KTC, K-, UC, BC) &nbsp;·&nbsp; DPMO = DPO × 1.000.000 &nbsp;·&nbsp; Level sigma = Φ⁻¹(1 − DPO) + 1,5, diklasifikasikan menurut Tabel 2.1</div>')
CAPS = capability(sm.D.sum(), sm.N.sum()) if len(sm) else None
if CAPS:
    H('<div class="grid">' + kpi(f"DPMO · {period}", fm(CAPS["dpmo"], 1), "defects per million opportunities", BLUE, "🎯") + kpi("Level Sigma", fm(CAPS["sigma"], 2) + " σ", "termasuk pergeseran 1,5σ", GREEN, "📶")
      + kpi("DPU", fm(CAPS["dpu"], 6), f"DPO = {fm(CAPS['dpo'], 7)}", AMBER, "🔢") + kpi("Posisi Tabel 2.1", CAPS["kelas"], "konversi DPMO ke sigma", VIOLET, "📋", small=True) + "</div><div style='height:14px'></div>")
grp = ([("Fase I", df.Fase == 1), ("Fase II", df.Fase == 2)] if df.Fase.nunique() == 2 else []) + [("Keseluruhan", pd.Series(True, index=df.index))]
ring = pd.DataFrame([[nm, df.D[mk].sum(), df.N[mk].sum(), *(lambda c_: [c_["dpu"], c_["dpo"], c_["dpmo"], c_["sigma"], c_["kelas"]])(capability(df.D[mk].sum(), df.N[mk].sum()))] for nm, mk in grp],
                    columns=["Kelompok", "Total cacat (biji)", "Total produksi (biji)", "DPU", "DPO", "DPMO", "Level sigma", "Posisi Tabel 2.1"])
cc = st.columns([1.35, 1])
with cc[0]:
    vv = v.copy(); sel = vv.index.isin(sm.index)
    colr = np.where(sel, AMBER, np.where(vv.Fase == 2, SKY, BLUE))
    cf = go.Figure(go.Bar(x=vv.Label, y=vv.DPMO, marker=dict(color=colr, line=dict(width=0), cornerradius=4), customdata=vv.Sigma, hovertemplate="<b>%{x}</b><br>DPMO = %{y:,.1f}<br>Level sigma = %{customdata:.2f}σ<extra></extra>", name="DPMO"))
    top = float(np.nanmax(vv.DPMO)) if len(vv) else 0
    for thr, lab in TABEL21:
        if top * 0.03 <= thr <= top * 1.4:
            cf.add_hline(y=thr, line=dict(color=GREEN, dash="dot", width=1.2))
            cf.add_annotation(xref="paper", x=0.99, y=thr, xanchor="right", yanchor="bottom", showarrow=False, text=f"batas {lab} = {fm(thr, 0)} DPMO", font=dict(color=GREEN, size=11), bgcolor="rgba(255,255,255,.9)")
    cf.update_layout(title="DPMO per periode", height=380, margin=dict(l=55, r=15, t=50, b=70), xaxis=dict(type="category", tickangle=-60), yaxis=dict(title="DPMO"), showlegend=False, bargap=0.25, separators=",.")
    st.plotly_chart(cf, width="stretch", theme=None)
    capt("Biru = Fase I, biru muda = Fase II, kuning = periode terpilih. Garis hijau putus-putus = batas level sigma Tabel 2.1 yang berada dalam rentang grafik.")
with cc[1]:
    sg = ring[["Kelompok", "Level sigma", "DPMO"]].iloc[::-1]
    gf = go.Figure(go.Bar(y=sg.Kelompok, x=sg["Level sigma"], orientation="h", marker=dict(color=[NAVY if k_ == "Keseluruhan" else SKY if k_ == "Fase II" else BLUE for k_ in sg.Kelompok], cornerradius=6),
                          text=[f"{fm(x_, 2)}σ · DPMO {fm(d_, 1)}" for x_, d_ in zip(sg["Level sigma"], sg.DPMO)], textposition="inside", insidetextanchor="end", textfont=dict(color="#fff", size=12), hoverinfo="skip"))
    for x0, x1, col_ in [(0, 3, "#FDE2E4"), (3, 4, "#FEF3C7"), (4, 5, "#DBEAFE"), (5, 6, "#D1FAE5")]: gf.add_vrect(x0=x0, x1=x1, fillcolor=col_, opacity=.6, line_width=0, layer="below")
    gf.update_layout(title="Level sigma per kelompok", height=250, margin=dict(l=90, r=30, t=50, b=35), xaxis=dict(range=[0, 6], dtick=1, ticksuffix="σ", showgrid=False), yaxis=dict(showgrid=False), showlegend=False, bargap=0.35)
    st.plotly_chart(gf, width="stretch", theme=None)
    tbl(ring[["Kelompok", "DPMO", "Level sigma", "Posisi Tabel 2.1"]].rename(columns={"Level sigma": "Sigma", "Posisi Tabel 2.1": "Tabel 2.1"}), {"DPMO": lambda x: fm(x, 1), "Sigma": lambda x: fm(x, 2)}, h=260)
if len(ring) == 3: capt(f"DPMO Fase II = {fm(ring.DPMO[1] / ring.DPMO[0], 2)} kali DPMO Fase I.")
with st.expander("Rincian perhitungan DPMO per kelompok dan per periode"):
    tbl(ring, {"Total cacat (biji)": fm, "Total produksi (biji)": fm, "DPU": lambda x: fm(x, 6), "DPO": lambda x: fm(x, 7), "DPMO": lambda x: fm(x, 1), "Level sigma": lambda x: fm(x, 2)}, h=200)
    per = v[["Label", "D", "N", "DPMO", "Sigma"]].assign(Posisi=lambda x: x.DPMO.map(kelas_tabel21)).rename(columns={"Label": "Periode", "D": "Cacat (biji)", "N": "Produksi (biji)", "Sigma": "Level sigma", "Posisi": "Posisi Tabel 2.1"})
    tbl(per, {"Cacat (biji)": fm, "Produksi (biji)": fm, "DPMO": lambda x: fm(x, 1), "Level sigma": lambda x: fm(x, 2)}, lambda r: r["Periode"] in set(sm.Label), 320)
    st.download_button("⬇ Unduh perhitungan DPMO (CSV)", per.to_csv(index=False).encode("utf-8"), "wireq_dpmo.csv", "text/csv")
 
# ----------------------------------------------------------------- D. Fishbone
sec("D. Root Cause Analysis — Diagram Fishbone")
capt("Isi masalah utama dan penyebab per kategori (satu penyebab per baris); diagram digambar otomatis. Isian awal adalah penyebab umum cacat paku L10 (KTC, K-, UC, BC) hasil wawancara, berlaku untuk proses secara umum, bukan per periode. Semua isian bisa diubah, dikosongkan, atau ditambah.")
st.session_state.setdefault("fb_problem", FB_PROBLEM)
for c_ in FB_CAT: st.session_state.setdefault(f"fb_{c_}", "\n".join(FB_DEF[c_]))
fc = st.columns([3, 1, 1], vertical_alignment="bottom")
problem = fc[0].text_input("Masalah utama (kepala ikan)", key="fb_problem", placeholder="mis. Cacat paku L10")
fc[1].button("↺ Isian awal", on_click=fb_reset, width="stretch"); fc[2].button("✕ Kosongkan", on_click=fb_clear, width="stretch")
causes = {}
with st.expander("✏️ Isi penyebab per kategori (6M)", expanded=False):
    for row in (FB_CAT[:3], FB_CAT[3:]):
        cols = st.columns(3)
        for col_, c_ in zip(cols, row):
            causes[c_] = [x.strip() for x in col_.text_area(c_, key=f"fb_{c_}", height=130, placeholder="Satu penyebab per baris").splitlines() if x.strip()]
st.plotly_chart(fishbone_fig(problem, causes), width="stretch", theme=None, config={"displaylogo": False, "toImageButtonOptions": {"filename": "fishbone_wireq", "scale": 2}})
fbt = pd.DataFrame([(c_, x) for c_ in FB_CAT for x in causes[c_]], columns=["Kategori", "Penyebab"])
capt(f"{len(fbt)} penyebab tercatat. Ikon kamera di pojok kanan atas grafik mengunduh diagram sebagai PNG.")
if len(fbt): st.download_button("⬇ Unduh daftar penyebab (CSV)", fbt.to_csv(index=False).encode("utf-8"), "wireq_fishbone.csv", "text/csv")
 
# ----------------------------------------------------------------- E. Evaluasi & ringkasan
sec("E. Process Evaluation & Summary")
if not len(sm): st.info("Pilih periode yang memiliki data untuk melihat evaluasi dan ringkasan.")
else:
    bad = sm[sm.Status != ST_OK]
    e1, e2 = st.columns(2)
    with e1:
        if bad.empty: box(f"**Stabilitas proses:** terkendali. δ̂ⱼ periode ini berada di antara BKB ({f6(F['BKB'])}) dan BKA ({f6(F['BKA'])}).", GREEN)
        else: box("**Stabilitas proses:** tidak terkendali. " + ", ".join(f"{r.Label}: δ̂ = {f6(r.delta)}, {r.Status.lower()}" for r in bad.itertuples()) + ".", RED)
    with e2: box(f"**Kapabilitas proses:** DPMO {fm(CAPS['dpmo'], 1)} dengan level sigma {fm(CAPS['sigma'], 2)}σ ({CAPS['kelas']} pada Tabel 2.1).", BLUE)
    if len(n2): capt(f"Fase II: {(n2.Status == ST_UP).sum()} dari {len(n2)} titik di atas BKA dan {(n2.Status == ST_DN).sum()} di bawah BKB, terhadap batas Fase I final.")
    phs = {int(k): g.d.sum() / g.n.sum() * 100 for k, g in df.groupby("Fase")}
    T_, D_ = sm.n.sum(), sm.d.sum(); pp = D_ / T_ * 100
    L = [f"**Kondisi produksi {MON[mo]} {yr}:** produksi {fm(T_)} {uni}, cacat {fm(D_)} {uni} (**{fm(pp, 3)}%**)."]
    tot = sm[CAT].sum().sort_values(ascending=False)
    if tot.sum() > 0: L.append(f"**Kategori cacat:** terbesar **{tot.index[0]}** ({fm(tot.iloc[0] / tot.sum() * 100, 1)}% dari cacat periode ini)" + (f", diikuti {tot.index[1]}." if tot.iloc[1] > 0 else "."))
    L.append(f"**MP Chart:** δ̂ⱼ = **{f6(float(sm.delta.mean()))}** terhadap GT {f6(F['GT'])}, BKA {f6(F['BKA'])}, BKB {f6(F['BKB'])} (n = {fm(M['n'])}, c = {fm(M['z'], 4)}); "
             + ("**terkendali**." if bad.empty else f"**{bad.Status.iloc[0].lower()}**, penyumbang utama **{M['contrib'].loc[bad.index[0]].idxmax()}**; perlu ditindaklanjuti bersama QC."))
    if M["removed"]: L.append(f"**Fase I:** batas final dari {F['m']} subgrup setelah {len(M['removed'])} titik dikeluarkan ({', '.join(M['removed'])}).")
    L.append(f"**Kapabilitas (DPMO):** DPMO **{fm(CAPS['dpmo'], 1)}**, level sigma **{fm(CAPS['sigma'], 2)}σ** ({CAPS['kelas']}). Keseluruhan data: DPMO {fm(ring.DPMO.iloc[-1], 1)} ({fm(ring['Level sigma'].iloc[-1], 2)}σ).")
    if len(phs) == 2: L.append(f"**Perbandingan fase:** cacat Fase I {fm(phs[1], 3)}% menjadi Fase II {fm(phs[2], 3)}% ({fm(phs[2] / phs[1], 2)}×); DPMO {fm(ring.DPMO[0], 1)} → {fm(ring.DPMO[1], 1)}.")
    if len(fbt): L.append(f"**Penyebab (fishbone):** {len(fbt)} penyebab tercatat pada {sum(1 for c_ in FB_CAT if causes[c_])} kategori 6M untuk masalah “{problem.strip() or 'Masalah utama'}”.")
    L.append("**Tindak lanjut:** " + ("pertahankan kondisi proses dan lanjutkan monitoring." if bad.empty else "konfirmasi penyebab bersama QC berdasarkan kondisi lapangan dan diagram fishbone, tetapkan tindakan korektif, lalu pantau apakah δ̂ⱼ kembali ke dalam batas."))
    box("<br>".join("• " + l for l in L), NAVY)
 
