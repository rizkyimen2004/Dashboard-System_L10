"""WIREQ - Wire Quality Monitoring System | PT Surabaya Wire | Steel Wire Nail L10.  Jalankan: streamlit run streamlit_app.py"""
import math, re, textwrap
import numpy as np, pandas as pd, plotly.graph_objects as go, streamlit as st
from scipy.stats import norm
import plotly.io as pio
 
st.set_page_config(page_title="WIREQ · Wire Quality Monitoring System", page_icon="🔩", layout="wide")
NAVY, INK, SLATE, AMBER, RED, GREEN, BLUE, SKY = "#0B2545", "#0F172A", "#64748B", "#F59E0B", "#E11D48", "#059669", "#0369A1", "#38BDF8"
FONT = "Inter, 'Segoe UI', Roboto, sans-serif"
 
# Template Plotly seragam untuk semua grafik
pio.templates["wireq"] = go.layout.Template(pio.templates["plotly_white"])
pio.templates["wireq"].layout.update(font=dict(family=FONT, size=12, color="#334155"), title=dict(font=dict(size=15, color=NAVY), x=0.01, xanchor="left"),
                                     colorway=[BLUE, AMBER, GREEN, RED, "#7C3AED"], xaxis=dict(gridcolor="#EEF2F6", linecolor="#CBD5E1"), yaxis=dict(gridcolor="#EEF2F6", linecolor="#CBD5E1", zerolinecolor="#E2E8F0"),
                                     hoverlabel=dict(bgcolor="#fff", bordercolor="#CBD5E1", font=dict(family=FONT, color=INK)), plot_bgcolor="#fff", paper_bgcolor="#fff")
pio.templates.default = "wireq"
 
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html,body,.stApp,[data-testid="stMarkdownContainer"],button,input,textarea,select{font-family:Inter,'Segoe UI',Roboto,sans-serif}
.stApp{background:#F3F6FA}
#MainMenu,footer,[data-testid="stToolbar"],[data-testid="stDecoration"]{visibility:hidden;height:0}
[data-testid="stHeader"]{background:transparent}
.block-container{padding-top:1.6rem;max-width:1300px}
.stApp h1,.stApp h2,.stApp h3{color:#0B2545}
[data-testid="stWidgetLabel"] *{color:#334155!important;font-weight:600;font-size:13px}
[data-testid="stMarkdownContainer"] p,[data-testid="stMarkdownContainer"] li,.stRadio label p,.stCheckbox label p{color:#0F172A}
[data-baseweb="select"]>div,[data-baseweb="input"]>div,[data-baseweb="base-input"],[data-baseweb="textarea"]{background:#fff!important;border-color:#CBD5E1!important;border-radius:10px!important}
[data-baseweb="select"] *,[data-baseweb="input"] input,[data-baseweb="textarea"] textarea{color:#0F172A!important}
[data-baseweb="textarea"] textarea{font-size:13.5px;line-height:1.55}
[data-testid="stExpander"]{background:#fff;border:1px solid #E2E8F0;border-radius:14px}[data-testid="stExpander"] summary *{color:#0B2545!important;font-weight:600}
[data-testid="stFileUploaderDropzone"]{background:#fff;border:1.5px dashed #94A3B8;border-radius:12px}[data-testid="stFileUploaderDropzone"] *{color:#0F172A!important}
[data-testid="stPlotlyChart"]{background:#fff;border:1px solid #E2E8F0;border-radius:16px;padding:10px;box-shadow:0 1px 2px rgba(15,23,42,.04),0 6px 18px rgba(15,23,42,.05)}
[data-testid="stAlert"]{border-radius:12px}
[data-testid="stBaseButton-primary"]{background:linear-gradient(90deg,#0B2545,#13315C 50%,#0369A1);border:0;color:#fff;font-weight:700;letter-spacing:1.5px;padding:.7rem 2rem;border-radius:12px;box-shadow:0 8px 20px rgba(11,37,69,.28);transition:transform .15s}
[data-testid="stBaseButton-primary"]:hover{transform:translateY(-1px)}[data-testid="stBaseButton-primary"] *{color:#fff!important}
[data-testid="stBaseButton-secondary"],[data-testid="stDownloadButton"] button{background:#fff;border:1px solid #CBD5E1;border-radius:10px;color:#0B2545;font-weight:600}
[data-testid="stBaseButton-secondary"] *,[data-testid="stDownloadButton"] button *{color:#0B2545!important}
[data-testid="stBaseButton-secondary"]:hover,[data-testid="stDownloadButton"] button:hover{border-color:#0369A1}
 
/* sidebar */
[data-testid="stSidebar"]{background:linear-gradient(180deg,#0B2545 0%,#0E2F52 60%,#13315C 100%);border-right:0}
[data-testid="stSidebar"] *{color:#CBD5E1}
[data-testid="stSidebar"] div[role="radiogroup"]{gap:6px;width:100%}
[data-testid="stSidebar"] div[role="radiogroup"] label{display:flex!important;width:100%!important;background:transparent;border:1px solid rgba(255,255,255,.08);border-left:3px solid transparent;border-radius:10px;padding:11px 14px;transition:background .15s}
[data-testid="stSidebar"] div[role="radiogroup"] label:hover{background:rgba(255,255,255,.06)}
[data-testid="stSidebar"] [data-baseweb="radio"]>div:first-child,[data-testid="stSidebar"] div[role="radiogroup"] label>div:first-child{display:none!important}
[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked){background:rgba(56,189,248,.14);border-color:rgba(56,189,248,.35);border-left-color:#F59E0B}
[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) *{color:#fff!important;font-weight:700}
[data-testid="stSidebar"] [data-testid="stRadioOption"]>div>div:not([data-testid="stMarkdownContainer"]){display:none!important}
[data-testid="stSidebar"] div[role="radiogroup"] label [data-testid="stMarkdownContainer"] p{color:#CBD5E1!important;font-size:14px}
[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) [data-testid="stMarkdownContainer"] p{color:#fff!important;font-weight:700}
.sb-brand{display:flex;gap:12px;align-items:center;margin:4px 0 26px}
.sb-logo{width:46px;height:46px;border-radius:12px;background:linear-gradient(135deg,#F59E0B,#FBBF24);display:flex;align-items:center;justify-content:center;font-size:23px;box-shadow:0 6px 14px rgba(245,158,11,.35)}
.sb-name{font-size:23px;font-weight:800;letter-spacing:4px;color:#fff!important;line-height:1}.sb-sub{font-size:9px;letter-spacing:1.6px;color:#94A3B8!important;margin-top:4px}
.sb-h{font-size:10.5px;letter-spacing:2.2px;font-weight:700;margin:6px 0 10px;color:#64748B!important}
.sb-card{background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.1);border-radius:12px;padding:14px 16px;margin-top:22px;font-size:12.5px;line-height:1.6}
.sb-card b{color:#fff!important}.sb-card .t{color:#FBBF24!important;font-size:11px;letter-spacing:1px}
 
/* header halaman analisis */
.banner{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;background:linear-gradient(120deg,#0B2545 0%,#13315C 55%,#0369A1 100%);border-radius:18px;padding:22px 28px;margin-bottom:4px;box-shadow:0 10px 26px rgba(11,37,69,.22);position:relative;overflow:hidden}
.banner:after{content:"";position:absolute;right:-60px;top:-60px;width:220px;height:220px;border-radius:50%;background:radial-gradient(circle,rgba(56,189,248,.25),transparent 70%)}
.banner .bt{font-size:24px;font-weight:800;color:#fff;letter-spacing:.3px}.banner .bs{color:#BFDBFE;font-size:13px;margin-top:2px}
.chip{display:inline-block;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.2);color:#fff;border-radius:999px;padding:7px 16px;margin-left:8px;font-weight:700;font-size:12.5px;letter-spacing:.6px;position:relative;z-index:1}
.cap{color:#475569;font-size:13px;line-height:1.6;margin:4px 0 10px}
 
/* tabel */
.tblwrap{overflow:auto;background:#fff;border:1px solid #E2E8F0;border-radius:14px;margin:10px 0;box-shadow:0 1px 2px rgba(15,23,42,.04)}
.tbl{border-collapse:collapse;width:100%;font-size:13px;color:#0F172A;font-variant-numeric:tabular-nums}
.tbl th{position:sticky;top:0;background:#F1F5F9;color:#475569;padding:10px 14px;text-align:left;font-size:11px;letter-spacing:.8px;text-transform:uppercase;border-bottom:1px solid #E2E8F0}
.tbl td{padding:9px 14px;border-bottom:1px solid #F1F5F9;color:#0F172A}.tbl tr:hover td{background:#F8FAFC}
.tbl tr.hl td{background:#FFF7E6;font-weight:600}.tbl .ok{color:#047857;font-weight:600}.tbl .bad{color:#E11D48;font-weight:700}
 
/* halaman panduan */
.hero{background:linear-gradient(120deg,#0B2545 0%,#13315C 55%,#0369A1 100%);border-radius:20px;padding:52px 56px;color:#fff;position:relative;overflow:hidden;box-shadow:0 14px 34px rgba(11,37,69,.25)}
.hero:before{content:"";position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.05) 1px,transparent 1px);background-size:34px 34px;mask-image:linear-gradient(90deg,transparent,#000 70%)}
.hero:after{content:"";position:absolute;right:-90px;bottom:-120px;width:380px;height:380px;border-radius:50%;background:radial-gradient(circle,rgba(245,158,11,.28),transparent 70%)}
.hero>*{position:relative;z-index:1}.hero h1{font-size:58px;letter-spacing:10px;margin:14px 0 0;color:#fff;font-weight:800}
.hero .sub{letter-spacing:3px;font-size:12.5px;color:#FBBF24;margin-top:2px;font-weight:600}.hero .tag{font-size:22px;margin-top:22px;font-weight:600;color:#fff}
.hero p{max-width:720px;color:#CBD5E1;margin-top:10px;line-height:1.65}.pill{display:inline-block;border:1px solid rgba(255,255,255,.3);background:rgba(255,255,255,.08);border-radius:999px;padding:4px 14px;font-size:11.5px;letter-spacing:1.5px;font-weight:600}
.sec{display:flex;align-items:center;gap:12px;margin:34px 0 14px;font-size:19px;font-weight:700;color:#0B2545}
.sec .no{display:inline-flex;align-items:center;justify-content:center;min-width:30px;height:30px;border-radius:8px;background:#0B2545;color:#FBBF24;font-size:14px;font-weight:800}
.sec:after{content:"";flex:1;height:1px;background:linear-gradient(90deg,#CBD5E1,transparent)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:14px}
.card{background:#fff;border:1px solid #E2E8F0;border-radius:16px;padding:18px 20px;box-shadow:0 1px 2px rgba(15,23,42,.04);transition:box-shadow .2s,transform .2s}
.card:hover{box-shadow:0 10px 24px rgba(15,23,42,.08);transform:translateY(-2px)}
.card h4{margin:0 0 6px;color:#0B2545;font-size:15px;font-weight:700}.card p{margin:0;color:#475569;font-size:13.5px;line-height:1.55}
.step .no{display:inline-block;background:#FFF7E6;color:#B45309;border:1px solid #FDE68A;border-radius:6px;padding:2px 9px;font-size:11px;font-weight:800;letter-spacing:1px;margin-bottom:8px}
.kpi{background:#fff;border:1px solid #E2E8F0;border-radius:16px;padding:16px 20px;position:relative;overflow:hidden;box-shadow:0 1px 2px rgba(15,23,42,.04)}
.kpi:before{content:"";position:absolute;left:0;top:0;bottom:0;width:4px;background:var(--c)}
.kpi .l{font-size:11px;color:#64748B;letter-spacing:.9px;text-transform:uppercase;font-weight:600}
.kpi .v{font-size:27px;font-weight:800;color:#0B2545;margin-top:4px;font-variant-numeric:tabular-nums;letter-spacing:-.3px}.kpi .v.sm{font-size:19px;padding-top:6px}
.kpi .s{font-size:12px;color:#64748B;margin-top:2px}
.box{border-left:4px solid;border-radius:12px;padding:13px 18px;margin:8px 0;background:#fff;border-top:1px solid #E2E8F0;border-right:1px solid #E2E8F0;border-bottom:1px solid #E2E8F0;color:#1E293B;line-height:1.65;box-shadow:0 1px 2px rgba(15,23,42,.04)}
.formula{background:#F8FAFC;border:1px dashed #CBD5E1;border-radius:12px;padding:10px 16px;color:#334155;font-size:13px;margin:6px 0 12px}
</style>""", unsafe_allow_html=True)
 
FAKTOR = 4926 / 30; CAT = ["KTC", "K-", "UC", "BC"]; K_OPP = len(CAT)
AB = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
MON = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
MI = dict(jan=0, feb=1, mar=2, apr=3, mei=4, may=4, jun=5, jul=6, agu=7, aug=7, sep=8, okt=9, oct=9, nov=10, des=11, dec=11)
DEMO = [["Jan 2024",1,1142605,1806,0,1205,0],["Feb 2024",1,882406,1221,419,0,0],["Mar 2024",1,882329,677,0,0,0],["Apr 2024",1,598873,0,0,0,547],["Mei 2024",1,926591,3100,0,584,0],["Jun 2024",1,866858,622,0,789,0],["Jul 2024",1,1055019,0,670,688,0],["Agu 2024",1,1017862,568,0,1848,626],["Sep 2024",1,909643,1379,1128,598,0],["Okt 2024",1,1135519,636,0,1924,694],["Nov 2024",1,978176,0,1158,637,0],["Des 2024",1,876531,620,610,0,0],["Jan 2025",1,949057,1197,578,0,0],["Feb 2025",1,950099,0,0,1105,0],["Mar 2025",1,997630,0,0,0,536],["Apr 2025",1,772453,0,0,566,679],["Mei 2025",1,952963,0,0,1064,621],["Jun 2025",1,849628,0,0,0,1195],["Jul 2025",1,1168833,1800,647,511,0],["Agu 2025",1,1043728,2537,607,598,0],["Sep 2025",1,998330,1071,0,1294,0],["Nov 2025",2,1031962,596,0,1861,0],["Des 2025",2,784868,0,0,1170,0],["Jan 2026",2,259036,1839,623,559,0],["Feb 2026",2,244298,0,0,1270,0],["Mar 2026",2,227898,595,1185,0,0],["Apr 2026",2,310140,0,0,0,606],["Mei 2026",2,244093,2433,0,1178,0],["Jun 2026",2,248199,1680,1143,1651,0]]
PAGES = ["1 · User Guide", "2 · Quality Control Analysis"]
# Tabel 2.1 (konversi DPMO ke level sigma, dengan pergeseran 1,5σ)
TABEL21 = [(691462, "1σ"), (308538, "2σ"), (66807, "3σ"), (6210, "4σ"), (233, "5σ"), (3.4, "6σ")]
 
# Fishbone: kategori 6M dan isian awal (penyebab umum dari wawancara; bisa diubah di dashboard)
FB_CAT = ["Man", "Machine", "Material", "Method", "Measurement", "Environment"]
FB_DEF = {"Man": ["Paham SOP kurang", "Setting beda-beda", "Training kurang", "Fokus operator kurang"],
          "Machine": ["Mesin sudah tua", "Komponen rusak", "Perawatan korektif", "Downtime perbaikan"],
          "Material": ["Struktur kawat beda", "Hasil tarik kurang", "Ganti supplier", "Suplai tak stabil"],
          "Method": ["Setting ulang", "Toleransi bawah", "Koordinasi lemah"],
          "Measurement": ["Pemeriksaan QC", "Interpretasi beda", "Standar kepala paku"],
          "Environment": ["Lembur produksi", "Pembersihan jarang", "Debu & kotoran"]}
FB_PROBLEM = "Cacat paku L10"
 
def fm(v, d=0): return f"{v:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
def H(x): st.markdown(x, unsafe_allow_html=True)
def sec(t):
    m = re.match(r"([A-Z])\.\s*(.*)", t)
    H(f'<div class="sec"><span class="no">{m[1]}</span>{m[2]}</div>' if m else f'<div class="sec">{t}</div>')
def card(t, p, cls=""): return f'<div class="card {cls}"><h4>{t}</h4><p>{p}</p></div>'
def box(t, color): H(f'<div class="box" style="border-left-color:{color}">{re.sub(r"[*][*](.+?)[*][*]", r"<b>\1</b>", t)}</div>')
def capt(t): H('<div class="cap">' + str(t).replace("<", "&lt;").replace(">", "&gt;") + "</div>")
def tbl(df, fmt=None, hl=None, h=300):
    fmt = fmt or {}; head = "".join(f"<th>{c}</th>" for c in df.columns); rows = ""
    for _, r in df.iterrows():
        rows += f'<tr{" class=hl" if hl and hl(r) else ""}>' + "".join(f"<td>{fmt[c].format(r[c]) if c in fmt else r[c]}</td>" for c in df.columns) + "</tr>"
    H(f'<div class="tblwrap" style="max-height:{h}px"><table class="tbl"><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>')
def kpi(l, v, s="", c=BLUE, small=False): return f'<div class="kpi" style="--c:{c}"><div class="l">{l}</div><div class="v{" sm" if small else ""}">{v}</div><div class="s">{s}&nbsp;</div></div>'
 
def pn(v):
    if pd.isna(v): return None
    if hasattr(v, "month") and hasattr(v, "year"): return f"{AB[v.month - 1]} {v.year}"
    s = str(v).strip().lower(); m = re.match(r"(\d{4})-(\d{1,2})", s)
    if m and 1 <= int(m[2]) <= 12: return f"{AB[int(m[2]) - 1]} {m[1]}"
    m = re.search(r"([a-z]{3})[a-z]*\.?\s*[-/]?\s*'?(\d{4})", s)
    return f"{AB[MI[m[1]]]} {m[2]}" if m and m[1] in MI else None
 
def normalize(raw):
    err, warn = [], []
    def key(pat, srch=False):
        f = re.search if srch else re.match
        return next((c for c in raw.columns if f(pat, re.sub(r"[\s_]", "", str(c).lower()))), None)
    cp, cs, cn, cd, cf = key(r"(periode|tanggal|date|bulan|period)"), key(r"(subgroup|subgrup|nosub|nomor)"), key(r"(produksi|sampel|ukuran|n$)"), key(r"(cacat|defect)", True), key(r"(fase|phase)")
    ck = {c: key(p) for c, p in zip(CAT, [r"ktc", r"k[-−–]", r"uc", r"bc"])}
    if cp is None: err.append("Kolom periode/tanggal tidak ditemukan (contoh nama kolom: Periode, Tanggal).")
    if cn is None: err.append("Kolom jumlah produksi/ukuran sampel tidak ditemukan (contoh: Produksi, Sampel).")
    if cd is None and not all(ck.values()): err.append("Kolom jumlah cacat tidak ditemukan (contoh: Cacat, atau kolom KTC, K-, UC, BC).")
    if err: return None, err, warn
    df = pd.DataFrame({"Periode": raw[cp].map(pn), "n": pd.to_numeric(raw[cn], errors="coerce")})
    df["Subgroup"] = pd.to_numeric(raw[cs], errors="coerce") if cs else np.nan
    for c in CAT: df[c] = pd.to_numeric(raw[ck[c]], errors="coerce") if ck[c] else np.nan
    cat_sum = df[CAT].sum(axis=1, min_count=1)
    df["d"] = pd.to_numeric(raw[cd], errors="coerce").fillna(cat_sum) if cd else cat_sum
    df["Fase"] = raw[cf].map(lambda v: 2 if re.search(r"2|ii", str(v), re.I) else 1) if cf else np.nan
    bad = df.Periode.isna() | ~(df.n > 0) | df.d.isna()
    if bad.any(): warn.append(f"{int(bad.sum())} baris dilewati (periode tidak terbaca, produksi ≤ 0, atau cacat kosong).")
    df = df[~bad]; wrong = (df.d > df.n) | (df.d < 0)
    if wrong.any(): warn.append(f"{int(wrong.sum())} baris dilewati (cacat negatif atau lebih besar dari produksi).")
    df = df[~wrong]
    if len(df) < 6: return None, [f"Data valid hanya {len(df)} subgroup; minimal 6 diperlukan."], warn
    df["y"] = df.Periode.str[4:].astype(int); df["m"] = df.Periode.str[:3].map(AB.index)
    df["Subgroup"] = df.Subgroup.fillna(df.groupby("Periode").cumcount() + 1)
    df = df.sort_values(["y", "m", "Subgroup"]).reset_index(drop=True)
    df["Label"] = np.where(df.duplicated("Periode", keep=False), df.Periode + " #" + df.Subgroup.astype(int).astype(str), df.Periode)
    return df, err, warn
 
def pchart(df, mode, revise):
    p = (df.d / df.n).to_numpy(); N = df.N.to_numpy(); D = df.D.to_numpy()
    base = np.where(df.Fase == 1)[0] if df.Fase.notna().any() else np.arange(len(df))
    if df[CAT].notna().all().all() and df[CAT].sum().sum() > 0:
        pb = np.sort(np.maximum(df.loc[base, CAT].div(df.loc[base, "n"], axis=0).mean().to_numpy(), 1e-12)); nC = int(math.ceil(max(5 / pb[1], 1 / pb[0])))
    else: nC = int(math.ceil(5 / max(p[base].mean(), 1e-9)))
    nof = np.full(len(df), float(nC)) if mode == "fixed" else N
    idx = base.copy(); rem = []; ok = True
    for _ in range(11):
        pbar = D[idx].sum() / N[idx].sum(); ooc = np.abs(p[idx] - pbar) > 3 * np.sqrt(pbar * (1 - pbar) / nof[idx]); ok = not ooc.any()
        if ok or not revise or len(idx) - ooc.sum() < 5: break
        rem += list(df.Label[idx[ooc]]); idx = idx[~ooc]
    w = 3 * np.sqrt(pbar * (1 - pbar) / nof)
    return dict(pbar=pbar, ucl=pbar + w, lcl=np.maximum(0, pbar - w), p=p, rem=rem, ok=ok, nC=nC, used=len(idx), nbase=len(base), nof=nof, base=base)
 
def sigma_of(dpo): return norm.ppf(1 - dpo) + 1.5 if 0 < dpo < 1 else float("nan")
def kelas_tabel21(dpmo):
    if dpmo > TABEL21[0][0]: return "di bawah 1σ"
    for (hi, a), (lo, b_) in zip(TABEL21[:-1], TABEL21[1:]):
        if lo < dpmo <= hi: return f"di antara {a} dan {b_}"
    return "6σ atau lebih"
def capability(d, n):
    """DPU = cacat / unit diperiksa; DPO = DPU / k (k = 4 jenis cacat); DPMO = DPO × 10⁶; level sigma = Φ⁻¹(1 − DPO) + 1,5."""
    dpu = d / n; dpo = dpu / K_OPP; dpmo = dpo * 1e6
    return dict(dpu=dpu, dpo=dpo, dpmo=dpmo, sigma=sigma_of(dpo), kelas=kelas_tabel21(dpmo))
 
def fishbone_fig(problem, causes):
    """Gambar diagram fishbone (Ishikawa): 3 tulang atas, 3 tulang bawah, kepala ikan di kanan."""
    f = go.Figure(); shapes = []; ann = []; LN = dict(color=NAVY, width=3); TW = dict(color="#64748B", width=1.4)
    joints = [3.2, 6.6, 10.0]; H_, DX = 4.0, 1.6                            # tinggi tulang & kemiringan
    shapes.append(dict(type="line", x0=-0.3, y0=0, x1=11.6, y1=0, line=LN))  # tulang punggung
    ann.append(dict(x=11.75, y=0, ax=11.3, ay=0, xref="x", yref="y", axref="x", ayref="y", text="", showarrow=True, arrowhead=2, arrowsize=1.2, arrowwidth=3, arrowcolor=NAVY))
    head = "<br>".join(textwrap.wrap(problem.strip() or "Masalah utama", 18)) or "Masalah utama"
    ann.append(dict(x=11.85, y=0, text=f"<b>{head}</b>", showarrow=False, xanchor="left", font=dict(size=15, color="#fff"), bgcolor=NAVY, bordercolor=AMBER, borderwidth=2, borderpad=10))
    for i, cat in enumerate(FB_CAT):
        xj = joints[i % 3]; sgn = 1 if i < 3 else -1; xt = xj - DX
        shapes.append(dict(type="line", x0=xt, y0=sgn * H_, x1=xj, y1=0, line=LN))
        ann.append(dict(x=xt, y=sgn * (H_ + 0.5), text=f"<b>{cat}</b>", showarrow=False, font=dict(size=13, color="#fff"), bgcolor=BLUE, borderpad=5))
        items = [c for c in causes.get(cat, []) if c.strip()]; m = len(items)
        if not m: continue
        fs = 12 if m <= 5 else 11 if m <= 7 else 10
        for k, txt in enumerate(items):
            yk = H_ * 0.92 * ((m - k) if sgn > 0 else -(k + 1)) / (m + 1)  # urutan isian = dari ujung tulang ke arah tulang punggung
            xb = xj - DX * abs(yk) / H_
            shapes.append(dict(type="line", x0=xb - 0.45, y0=yk, x1=xb, y1=yk, line=TW))
            ann.append(dict(x=xb - 0.5, y=yk, text=txt.strip(), showarrow=False, xanchor="right", font=dict(size=fs, color=INK)))
    f.update_layout(shapes=shapes, annotations=ann, height=580, showlegend=False, margin=dict(l=10, r=10, t=50, b=10),
                    title=dict(text="Diagram Fishbone (Sebab-Akibat)"),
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
st.sidebar.markdown('<div class="sb-card"><div class="t">PERUSAHAAN</div><b>PT Surabaya Wire</b><br>Steel Wire Nail L10<br><br><div class="t">FOKUS</div>Monitor Quality · Control Process · Improve Performance</div>', unsafe_allow_html=True)
 
# ================================================================= PAGE 1
if page == PAGES[0]:
    H('<div class="hero"><span class="pill">STEEL WIRE NAIL · L10</span><h1>WIREQ</h1><div class="sub">WIRE QUALITY MONITORING SYSTEM</div>'
      '<div class="tag">Monitor Quality. Control Process. Improve Performance.</div>'
      '<p>Sistem monitoring kualitas produksi paku kawat baja L10 di PT Surabaya Wire. Unggah data produksi, analisis kestabilan proses dengan Statistical Process Control, ukur kapabilitas proses dengan DPMO dan level sigma, lalu telusuri penyebab cacat dengan diagram fishbone.</p></div>')
    sec("A. About the Dashboard")
    H('<div class="grid">' + "".join(card(t, p) for t, p in [("📈 Memantau Kualitas", "Melihat jumlah produksi, cacat, dan produk baik tiap periode."), ("⚖️ Kestabilan Proses", "Mengevaluasi apakah proses berada dalam batas kendali statistik."), ("🎯 Kapabilitas Proses", "Mengukur kemampuan proses dengan DPMO dan level sigma."), ("🐟 Analisis Penyebab", "Menyusun penyebab cacat per kategori 6M dalam diagram fishbone."), ("🧭 Dukungan Keputusan", "Memberi dasar data untuk tindak lanjut pengendalian kualitas bersama QC.")]) + "</div>")
    sec("B. Understanding the Analysis")
    a, b = st.columns([1.05, 1])
    with a:
        H('<div class="grid" style="grid-template-columns:1fr 1fr">' + "".join(card(t, p) for t, p in [
            ("P-Chart", "Peta kendali untuk proporsi cacat: pᵢ = dᵢ / nᵢ. Titik di luar batas menandakan kemungkinan penyebab khusus."),
            ("Central Line (CL)", "Rata-rata proporsi cacat proses: p̄ = total cacat / total produksi."),
            ("UCL & LCL", "p̄ ± 3√[p̄(1−p̄)/n], dengan LCL tidak kurang dari 0."),
            ("DPMO", "Defects per million opportunities: DPU ÷ 4 jenis cacat × 1.000.000."),
            ("Level Sigma", "Φ⁻¹(1 − DPO) + 1,5. Makin tinggi, makin kapabel proses (Tabel 2.1)."),
            ("Diagram Fishbone", "Memetakan penyebab cacat menurut Man, Machine, Material, Method, Measurement, Environment.")]) + "</div>")
    with b:
        xs = list(range(1, 15)); ys = [20, 22, 19, 21, 18, 23, 20, 34, 21, 19, 22, 20, 6, 21]; out = [y > 33 or y < 9 for y in ys]
        f = go.Figure()
        for n, v, c, dsh in [("UCL", 33, RED, "dash"), ("CL", 21, GREEN, "solid"), ("LCL", 9, RED, "dash")]: f.add_trace(go.Scatter(x=[1, 14], y=[v, v], mode="lines", name=n, line=dict(color=c, dash=dsh, width=1.5)))
        f.add_trace(go.Scatter(x=xs, y=ys, mode="lines+markers", name="Proporsi cacat", line=dict(color=BLUE, width=1.8), marker=dict(size=9, color=[RED if o else BLUE for o in out], symbol=["diamond" if o else "circle" for o in out], line=dict(color="#fff", width=1.5))))
        f.add_annotation(x=8, y=34, text="Di luar batas", ax=40, ay=-25, arrowcolor=RED, font=dict(color=RED)); f.add_annotation(x=5, y=18, text="Di dalam batas", ax=0, ay=40, arrowcolor=BLUE, font=dict(color=BLUE))
        f.update_layout(title="Ilustrasi cara membaca P-Chart (data contoh)", height=380, margin=dict(l=40, r=10, t=50, b=30), legend=dict(orientation="h", y=-0.12), yaxis_title="% cacat")
        st.plotly_chart(f, width="stretch", theme=None)
    sec("C. How to Use WIREQ")
    H('<div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(180px,1fr))">' + "".join(card(f'<span class="no">STEP {i:02d}</span><br>{t}', p, "step") for i, (t, p) in enumerate([
        ("Upload Data", "Unggah file Excel atau CSV berisi data produksi (atau pakai data contoh/input manual)."), ("Select Period", "Pilih bulan dan tahun yang akan dianalisis."),
        ("Evaluate Stability", "Baca P-Chart: apakah proses terkendali atau tidak."), ("Measure Capability", "Lihat DPMO dan level sigma periode terpilih."),
        ("Find Root Cause", "Isi diagram fishbone, lalu tindak lanjuti bersama QC dan lapangan.")], 1)) + "</div>")
    st.write(""); st.button("START ANALYSIS  →", type="primary", on_click=lambda: st.session_state.update(page=PAGES[1]))
    st.stop()
 
# ================================================================= PAGE 2
bn = st.empty()
sec("A. Data Management")
src = st.radio("Sumber data", ["Dataset contoh (data notebook L10)", "Upload Excel / CSV", "Input manual"], horizontal=True)
unit = st.radio("Satuan data produksi & cacat", ["kg (dikonversi 164,2 biji/kg)", "biji / unit"], horizontal=True, index=0 if src.startswith("Dataset") else 1, key="u" + src)
raw = None
if src.startswith("Dataset"):
    raw = pd.DataFrame(DEMO, columns=["Periode", "Fase", "Produksi"] + CAT); raw["Subgroup"] = range(1, len(raw) + 1); raw["Cacat"] = raw[CAT].sum(axis=1)
elif src.startswith("Upload"):
    up = st.file_uploader("File data (.xlsx / .csv)", type=["xlsx", "xls", "csv"])
    capt("Kolom minimal: Periode/Tanggal, Subgroup (opsional), Produksi (ukuran sampel), Cacat. Opsional: KTC, K-, UC, BC, Fase (1/2).")
    if up is not None:
        try: raw = pd.read_csv(up) if up.name.lower().endswith(".csv") else pd.read_excel(up)
        except Exception as e: st.error(f"File tidak dapat dibaca: {e}")
else:
    tpl = pd.DataFrame({"Periode": pd.Series([None] * 8, dtype="object"), "Subgroup": pd.Series([None] * 8, dtype="float"), "Produksi": pd.Series([None] * 8, dtype="float"), "Cacat": pd.Series([None] * 8, dtype="float"),
                        **{c: pd.Series([None] * 8, dtype="float") for c in CAT}})
    capt("Isi tabel (contoh periode: Jan 2024). Kolom Cacat boleh kosong jika KTC, K-, UC, BC diisi. Tambah baris dengan baris kosong paling bawah. Minimal 6 subgroup.")
    raw = st.data_editor(tpl, num_rows="dynamic", width="stretch", key="manual")
if raw is None:
    st.info("Pilih atau unggah data untuk memulai analisis."); st.stop()
df, errs, warns = normalize(raw)
for w in warns: st.warning(w)
if errs:
    for e in errs: st.error(e)
    st.stop()
f = FAKTOR if unit.startswith("kg") else 1.0
df["N"] = df.n * f; df["D"] = df.d * f
uni = "kg" if unit.startswith("kg") else "unit"
st.success(f"Struktur data valid: {len(df)} subgroup · {df.Periode.nunique()} periode" + (" · kolom Fase terbaca" if df.Fase.notna().any() else " · tanpa kolom Fase (seluruh data jadi baseline)") + (" · kategori cacat tersedia" if df[CAT].notna().all().all() else ""))
with st.expander("Preview data (10 baris pertama)"): tbl(df[["Periode", "Subgroup", "n", "d"] + CAT + (["Fase"] if df.Fase.notna().any() else [])].head(10), {"n": "{:,.0f}", "d": "{:,.0f}"}, h=300)
 
sec("B. Filter Analysis")
c = st.columns(4); years = sorted(df.y.unique())
yr = c[0].selectbox("Tahun produksi", years, index=years.index(2024) if 2024 in years else 0)
mo = c[1].selectbox("Bulan produksi", range(12), format_func=lambda i: MON[i])
mode = c[2].selectbox("Ukuran sampel batas kendali", ["fixed", "actual"], format_func=lambda x: "Tetap (Cochran, sesuai Bab 2)" if x == "fixed" else "Aktual per subgroup (nᵢ)")
rng = c[3].selectbox("Rentang grafik", ["Seluruh periode", "Tahun terpilih"])
revise = st.checkbox("Revisi batas kendali iteratif (titik di luar batas pada baseline dikeluarkan lalu batas dihitung ulang)", value=True)
P = pchart(df, mode, revise)
df["p"] = P["p"] * 100; df["CL"] = P["pbar"] * 100; df["UCL"] = P["ucl"] * 100; df["LCL"] = P["lcl"] * 100
df["Status"] = np.where(P["p"] > P["ucl"], "OOC ▲ di atas UCL", np.where(P["p"] < P["lcl"], "OOC ▼ di bawah LCL", "Terkendali"))
cap_rows = [capability(r.D, r.N) for r in df.itertuples()]
df["DPMO"] = [r["dpmo"] for r in cap_rows]; df["Sigma"] = [r["sigma"] for r in cap_rows]
sm = df[(df.y == yr) & (df.m == mo)]; period = f"{AB[mo]} {yr}"
_bad = sm[sm.Status != "Terkendali"]; _st = ("NO DATA", "#64748B") if not len(sm) else ("● IN CONTROL", "#059669") if _bad.empty else ("● OUT OF CONTROL", "#E11D48")
bn.markdown(f'<div class="banner"><div><div class="bt">Quality Control Analysis</div><div class="bs">WIREQ · Steel Wire Nail L10 · PT Surabaya Wire</div></div><div><span class="chip">📅 {MON[mo]} {yr}</span><span class="chip" style="background:{_st[1]};border-color:{_st[1]}">{_st[0]}</span></div></div>', unsafe_allow_html=True)
if mode == "actual" and (df.Status != "Terkendali").mean() > .6:
    st.warning("Pada mode nᵢ aktual, ukuran sampel sangat besar sehingga batas kendali sangat sempit dan hampir semua titik tampak di luar batas (overdispersi). Gunakan mode Tetap (Cochran) bila itu metode yang dipakai pada analisis.")
 
sec(f"C. Production Overview — {MON[mo]} {yr}")
if len(sm):
    T, Dd = sm.n.sum(), sm.d.sum(); us = f" {uni}" if uni == "kg" else ""
    H('<div class="grid">' + kpi("Total Production", f"{fm(T)}{us}", "jumlah diperiksa") + kpi("Total Defect", f"{fm(Dd)}{us}", "KTC + K- + UC + BC", RED) + kpi("Good Products", f"{fm(T - Dd)}{us}", "produk sesuai standar", GREEN) + kpi("Defect Percentage", f"{fm(Dd / T * 100, 3)} %", f"CL proses {fm(P['pbar'] * 100, 3)} %", AMBER) + "</div>")
else: st.warning(f"Tidak ada data untuk {MON[mo]} {yr}.")
 
sec("D. Statistical Process Control — P-Chart")
capt(f"pᵢ = dᵢ/nᵢ · CL = p̄ = {fm(P['pbar'] * 100, 4)}% · UCL = p̄ + 3√[p̄(1−p̄)/nᵢ] · LCL = max(0, p̄ − 3√[p̄(1−p̄)/nᵢ]) · "
           + (f"n tetap Cochran = {fm(P['nC'])}" if mode == "fixed" else "nᵢ aktual (biji)") + f" · baseline {P['used']} dari {P['nbase']} subgroup" + (f" (dikeluarkan: {', '.join(P['rem'])})" if P["rem"] else "") + ("" if P["ok"] else " · belum konvergen"))
v = df if rng == "Seluruh periode" else df[df.y == yr]
fig = go.Figure()
for n, col, dsh in [("UCL", RED, "dash"), ("CL", GREEN, "solid"), ("LCL", RED, "dash")]: fig.add_trace(go.Scatter(x=v.Label, y=v[n], name=n, mode="lines", line=dict(color=col, dash=dsh, width=1.5), hoverinfo="skip"))
oc = v.Status != "Terkendali"
fig.add_trace(go.Scatter(x=v.Label, y=v.p, name="pᵢ (% cacat)", mode="lines+markers", line=dict(color=BLUE, width=1.6), marker=dict(size=9, color=np.where(oc, RED, BLUE), symbol=np.where(oc, "diamond", "circle"), line=dict(color="#fff", width=1.5)),
    customdata=np.c_[v.n, v.d, v.UCL, v.LCL, v.Status], hovertemplate="<b>%{x}</b><br>pᵢ = %{y:.4f}%<br>nᵢ = %{customdata[0]:,.0f} · dᵢ = %{customdata[1]:,.0f}<br>UCL = %{customdata[2]:.4f}% · LCL = %{customdata[3]:.4f}%<br>%{customdata[4]}<extra></extra>"))
if len(sm): s2 = sm[sm.index.isin(v.index)]; fig.add_trace(go.Scatter(x=s2.Label, y=s2.p, name="Periode terpilih", mode="markers", hoverinfo="skip", marker=dict(size=20, symbol="circle-open", color=AMBER, line=dict(width=3))))
fig.update_layout(height=440, margin=dict(l=60, r=20, t=30, b=60), xaxis=dict(type="category", tickangle=-60), yaxis=dict(title="Proporsi cacat (%)"), legend=dict(orientation="h", y=1.1))
st.plotly_chart(fig, width="stretch", theme=None)
tb = v[["Label", "n", "d", "p", "LCL", "CL", "UCL", "Status"]].rename(columns={"Label": "Subgroup", "n": f"Produksi ({uni})", "d": f"Cacat ({uni})", "p": "pᵢ (%)"})
tbh = tb.copy(); tbh["Status"] = tbh.Status.map(lambda t: f'<span class="{"ok" if t == "Terkendali" else "bad"}">{t}</span>')
tbl(tbh, {tb.columns[1]: "{:,.0f}", tb.columns[2]: "{:,.0f}", "pᵢ (%)": "{:.4f}", "LCL": "{:.4f}", "CL": "{:.4f}", "UCL": "{:.4f}"}, lambda r: r["Subgroup"] in set(sm.Label), 320)
st.download_button("⬇ Unduh hasil perhitungan P-Chart (CSV)", tb.to_csv(index=False).encode("utf-8"), "wireq_hasil_pchart.csv", "text/csv")
 
# ----------------------------------------------------------------- E. Kapabilitas proses (DPMO)
sec("E. Process Capability — DPMO & Level Sigma")
H(f'<div class="formula">DPU = total cacat ÷ unit diperiksa &nbsp;·&nbsp; DPO = DPU ÷ {K_OPP} (opportunity: KTC, K-, UC, BC) &nbsp;·&nbsp; DPMO = DPO × 1.000.000 &nbsp;·&nbsp; Level sigma = Φ⁻¹(1 − DPO) + 1,5, diklasifikasikan menurut Tabel 2.1</div>')
CAPS = capability(sm.D.sum(), sm.N.sum()) if len(sm) else None
if CAPS:
    H('<div class="grid">' + kpi(f"DPMO · {period}", fm(CAPS["dpmo"], 1), "defects per million opportunities", BLUE) + kpi("Level Sigma", fm(CAPS["sigma"], 2) + " σ", "termasuk pergeseran 1,5σ", GREEN)
      + kpi("DPU", fm(CAPS["dpu"], 6), f"DPO = {fm(CAPS['dpo'], 7)}", AMBER) + kpi("Posisi Tabel 2.1", CAPS["kelas"], "konversi DPMO ke sigma", NAVY, small=True) + "</div><div style='height:14px'></div>")
grp = ([("Fase I", df.Fase == 1), ("Fase II", df.Fase == 2)] if df.Fase.notna().any() and df.Fase.nunique() == 2 else []) + [("Keseluruhan", df.Fase.notna() | df.Fase.isna())]
ring = pd.DataFrame([[nm, df.D[mk].sum(), df.N[mk].sum(), *(lambda c_: [c_["dpu"], c_["dpo"], c_["dpmo"], c_["sigma"], c_["kelas"]])(capability(df.D[mk].sum(), df.N[mk].sum()))] for nm, mk in grp],
                    columns=["Kelompok", "Total cacat (biji)", "Total produksi (biji)", "DPU", "DPO", "DPMO", "Level sigma", "Posisi Tabel 2.1"])
cc = st.columns([1.35, 1])
with cc[0]:
    vv = v.copy(); sel = vv.index.isin(sm.index)
    colr = np.where(sel, AMBER, np.where(vv.Fase == 2, SKY, BLUE)) if vv.Fase.notna().any() else np.where(sel, AMBER, BLUE)
    cf = go.Figure(go.Bar(x=vv.Label, y=vv.DPMO, marker=dict(color=colr, line=dict(width=0)), customdata=np.c_[vv.Sigma, vv.Fase.fillna(0)],
                          hovertemplate="<b>%{x}</b><br>DPMO = %{y:,.1f}<br>Level sigma = %{customdata[0]:.2f}σ<extra></extra>", name="DPMO"))
    top = float(np.nanmax(vv.DPMO)) if len(vv) else 0
    for thr, lab in TABEL21:
        if top * 0.03 <= thr <= top * 1.4:
            cf.add_hline(y=thr, line=dict(color=GREEN, dash="dot", width=1.2))
            cf.add_annotation(xref="paper", x=0.99, y=thr, xanchor="right", yanchor="bottom", showarrow=False, text=f"batas {lab} = {fm(thr, 0)} DPMO", font=dict(color=GREEN, size=11), bgcolor="rgba(255,255,255,.9)")
    cf.update_layout(title="DPMO per periode", height=380, margin=dict(l=55, r=15, t=50, b=70), xaxis=dict(type="category", tickangle=-60), yaxis=dict(title="DPMO"), showlegend=False, bargap=0.25)
    st.plotly_chart(cf, width="stretch", theme=None)
    capt("Batang biru tua = Fase I, biru muda = Fase II, kuning = periode terpilih. Garis hijau putus-putus = batas level sigma pada Tabel 2.1 yang berada dalam rentang grafik.")
with cc[1]:
    sg = ring[["Kelompok", "Level sigma", "DPMO"]].iloc[::-1]
    gf = go.Figure(go.Bar(y=sg.Kelompok, x=sg["Level sigma"], orientation="h", marker=dict(color=[NAVY if k_ == "Keseluruhan" else SKY if k_ == "Fase II" else BLUE for k_ in sg.Kelompok]),
                          text=[f"{fm(x_, 2)}σ · DPMO {fm(d_, 1)}" for x_, d_ in zip(sg["Level sigma"], sg.DPMO)], textposition="inside", insidetextanchor="end", textfont=dict(color="#fff", size=12), hoverinfo="skip"))
    for x0, x1, col_ in [(0, 3, "#FDE2E4"), (3, 4, "#FEF3C7"), (4, 5, "#DBEAFE"), (5, 6, "#D1FAE5")]: gf.add_vrect(x0=x0, x1=x1, fillcolor=col_, opacity=.6, line_width=0, layer="below")
    gf.update_layout(title="Level sigma per kelompok", height=250, margin=dict(l=90, r=30, t=50, b=35), xaxis=dict(range=[0, 6], dtick=1, ticksuffix="σ", showgrid=False), yaxis=dict(showgrid=False), showlegend=False, bargap=0.35)
    st.plotly_chart(gf, width="stretch", theme=None)
    tbl(ring[["Kelompok", "DPMO", "Level sigma", "Posisi Tabel 2.1"]].rename(columns={"Level sigma": "Sigma", "Posisi Tabel 2.1": "Tabel 2.1"}), {"DPMO": "{:,.1f}", "Sigma": "{:.2f}"}, h=260)
if len(ring) == 3: capt(f"DPMO Fase II = {fm(ring.DPMO[1] / ring.DPMO[0], 2)} kali DPMO Fase I.")
with st.expander("Rincian perhitungan DPMO per kelompok dan per periode"):
    tbl(ring, {"Total cacat (biji)": "{:,.0f}", "Total produksi (biji)": "{:,.0f}", "DPU": "{:.6f}", "DPO": "{:.7f}", "DPMO": "{:,.1f}", "Level sigma": "{:.2f}"}, h=200)
    per = v[["Label", "D", "N", "DPMO", "Sigma"]].assign(Posisi=lambda x: x.DPMO.map(kelas_tabel21)).rename(columns={"Label": "Periode", "D": "Cacat (biji)", "N": "Produksi (biji)", "Sigma": "Level sigma", "Posisi": "Posisi Tabel 2.1"})
    tbl(per, {"Cacat (biji)": "{:,.0f}", "Produksi (biji)": "{:,.0f}", "DPMO": "{:,.1f}", "Level sigma": "{:.2f}"}, lambda r: r["Periode"] in set(sm.Label), 320)
    st.download_button("⬇ Unduh perhitungan DPMO (CSV)", per.to_csv(index=False).encode("utf-8"), "wireq_dpmo.csv", "text/csv")
 
# ----------------------------------------------------------------- F. Fishbone
sec("F. Root Cause Analysis — Diagram Fishbone")
capt("Isi masalah utama dan penyebab per kategori (satu penyebab per baris); diagram digambar otomatis. Isian awal adalah penyebab umum cacat paku L10 (KTC, K-, UC, BC) hasil wawancara, berlaku untuk proses secara umum, bukan per periode. Semua isian bisa diubah, dikosongkan, atau ditambah.")
st.session_state.setdefault("fb_problem", FB_PROBLEM)
for c_ in FB_CAT: st.session_state.setdefault(f"fb_{c_}", "\n".join(FB_DEF[c_]))
fc = st.columns([3, 1, 1], vertical_alignment="bottom")
problem = fc[0].text_input("Masalah utama (kepala ikan)", key="fb_problem", placeholder="mis. Cacat paku L10")
fc[1].button("↺ Isian awal", on_click=fb_reset, width="stretch"); fc[2].button("✕ Kosongkan", on_click=fb_clear, width="stretch")
causes = {}
with st.expander("✏️ Isi penyebab per kategori (6M)", expanded=True):
    for row in (FB_CAT[:3], FB_CAT[3:]):
        cols = st.columns(3)
        for col_, c_ in zip(cols, row):
            causes[c_] = [x.strip() for x in col_.text_area(c_, key=f"fb_{c_}", height=130, placeholder="Satu penyebab per baris").splitlines() if x.strip()]
st.plotly_chart(fishbone_fig(problem, causes), width="stretch", theme=None, config={"displaylogo": False, "toImageButtonOptions": {"filename": "fishbone_wireq", "scale": 2}})
fbt = pd.DataFrame([(c_, x) for c_ in FB_CAT for x in causes[c_]], columns=["Kategori", "Penyebab"])
capt(f"{len(fbt)} penyebab tercatat. Ikon kamera di pojok kanan atas grafik mengunduh diagram sebagai PNG.")
if len(fbt): st.download_button("⬇ Unduh daftar penyebab (CSV)", fbt.to_csv(index=False).encode("utf-8"), "wireq_fishbone.csv", "text/csv")
 
# ----------------------------------------------------------------- G. Evaluasi & ringkasan
sec("G. Process Evaluation & Summary")
if not len(sm): st.info("Pilih periode yang memiliki data untuk melihat evaluasi dan ringkasan.")
else:
    bad = sm[sm.Status != "Terkendali"]
    e1, e2 = st.columns(2)
    with e1:
        if bad.empty: box("**Stabilitas proses:** terkendali (in control). Semua titik periode ini berada di antara LCL dan UCL.", GREEN)
        else: box("**Stabilitas proses:** tidak terkendali. " + ", ".join(f"{r.Label}: {r.Status}" for r in bad.itertuples()) + ".", RED)
    with e2: box(f"**Kapabilitas proses:** DPMO {fm(CAPS['dpmo'], 1)} dengan level sigma {fm(CAPS['sigma'], 2)}σ ({CAPS['kelas']} pada Tabel 2.1).", BLUE)
    n2 = df[df.Fase == 2] if df.Fase.notna().any() else df.iloc[0:0]
    if len(n2): capt(f"Fase II: {(n2.Status != 'Terkendali').sum()} dari {len(n2)} subgroup di luar batas kendali. Seluruh periode: {(df.Status != 'Terkendali').sum()} dari {len(df)}.")
    else: capt(f"Seluruh periode: {(df.Status != 'Terkendali').sum()} dari {len(df)} subgroup di luar batas kendali.")
    has_cat = bool(df[CAT].notna().all().all() and df[CAT].sum().sum() > 0)
    phs = {int(k): g.d.sum() / g.n.sum() * 100 for k, g in df.groupby("Fase")} if df.Fase.notna().any() else {}
    T_, D_ = sm.n.sum(), sm.d.sum(); pp = D_ / T_ * 100
    L = [f"**Kondisi produksi {MON[mo]} {yr}:** produksi {fm(T_)} {uni}, cacat {fm(D_)} {uni} (**{fm(pp, 3)}%**), yaitu {fm(pp / (P['pbar'] * 100), 2)}× CL proses ({fm(P['pbar'] * 100, 3)}%)."]
    if has_cat and sm[CAT].sum().sum() > 0: tot = sm[CAT].sum().sort_values(ascending=False); L.append(f"**Kategori cacat:** terbesar **{tot.index[0]}** ({fm(tot.iloc[0] / tot.sum() * 100, 1)}% dari cacat periode ini), diikuti {tot.index[1]}.")
    L.append("**Stabilitas:** " + ("terkendali, semua titik periode ini berada dalam batas kendali." if bad.empty else f"**tidak terkendali** ({len(bad)} subgroup di luar batas: {', '.join(bad.Label)}); perlu ditindaklanjuti bersama QC."))
    L.append(f"**Kapabilitas (DPMO):** DPMO **{fm(CAPS['dpmo'], 1)}**, level sigma **{fm(CAPS['sigma'], 2)}σ** ({CAPS['kelas']})." + (f" Keseluruhan data: DPMO {fm(ring.DPMO.iloc[-1], 1)} ({fm(ring['Level sigma'].iloc[-1], 2)}σ)." if len(ring) else ""))
    if len(phs) == 2: L.append(f"**Perbandingan fase:** cacat Fase I {fm(phs[1], 3)}% menjadi Fase II {fm(phs[2], 3)}% ({fm(phs[2] / phs[1], 2)}×); DPMO {fm(ring.DPMO[0], 1)} → {fm(ring.DPMO[1], 1)}.")
    if len(fbt): L.append(f"**Penyebab (fishbone):** {len(fbt)} penyebab tercatat pada {sum(1 for c_ in FB_CAT if causes[c_])} kategori 6M untuk masalah “{problem.strip() or 'Masalah utama'}”.")
    L.append("**Tindak lanjut:** " + ("pertahankan kondisi proses dan lanjutkan monitoring." if bad.empty else "konfirmasi penyebab bersama QC berdasarkan kondisi lapangan dan diagram fishbone, tetapkan tindakan korektif, lalu pantau apakah titik kembali ke dalam batas."))
    box("<br>".join("• " + l for l in L), NAVY)
 
