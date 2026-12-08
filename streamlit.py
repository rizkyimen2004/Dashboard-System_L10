"""WIREQ - Wire Quality Monitoring System | PT Surabaya Wire | Steel Wire Nail L10.
Peta kendali: Diagram Multivariat P / MP Chart (Cozzucoli, 2009), sesuai notebook Mp_Chart_Paku_L10_FINAL_revisi5.
Kapabilitas proses: DPMO dan level sigma. Analisis penyebab: diagram fishbone (6M).
Jalankan: streamlit run streamlit_app.py"""
import math, re, textwrap
import numpy as np, pandas as pd, plotly.graph_objects as go, streamlit as st
from scipy.stats import norm
import plotly.io as pio
 
st.set_page_config(page_title="WIREQ · Wire Quality Monitoring System", page_icon="🔩", layout="wide")
NAVY, INK, SLATE, AMBER, RED, GREEN, BLUE, SKY, TEAL, VIOLET, ORANGE = "#0B3B75", "#0F172A", "#64748B", "#F59E0B", "#E11D48", "#16A34A", "#2563EB", "#60A5FA", "#0F766E", "#7C3AED", "#F97316"
FONT = "Inter, 'Segoe UI', Roboto, sans-serif"
CAT_COL = {"KTC": "#2563EB", "K-": "#F97316", "UC": "#16A34A", "BC": "#0F766E"}
KEYS = ['#0B3B75', '#0A3266', '#082A57', '#0E4A93', '#1D5FB8', '#2563EB', '#3B82F6', '#60A5FA', '#93C5FD', '#BFDBFE', '#DBEAFE', '#E0ECFF', '#EFF6FF', '#1D4ED8', '#1E3A8A', '#0EA5E9', '#22D3EE', '#E9EEF5', 'rgba(37,99,235', 'rgba(59,130,246', 'rgba(34,211,238', 'rgba(11,59,117']
 
TEMA = {  # warna utama dashboard (sidebar, header, tabel, judul); warna kategori cacat tetap
    "Maroon": None,
    "Coklat Muda": ["#93704D","#8A6846","#7E5E3F","#A47E58","#B89068","#B07D4F","#C08A5B","#D4A373","#E3C29B","#EBD5B8","#F3E5D2","#F7EBDC","#FBF5EC","#8A5A2B","#5C3D22","#D4A373","#E9C46A","#F4EEE6","rgba(176,125,79","rgba(192,138,91","rgba(233,196,106","rgba(123,91,62"],
    "Hijau Toska": ["#0B4F4A","#0A433F","#073632","#0E6B63","#13857A","#0D9488","#14B8A6","#2DD4BF","#5EEAD4","#99F6E4","#CCFBF1","#D5FBF4","#F0FDFA","#0F766E","#134E4A","#10B981","#34D399","#E6EFED","rgba(13,148,136","rgba(20,184,166","rgba(52,211,153","rgba(11,79,74"],
    "Biru Navy": KEYS,
    "Ungu Indigo": ["#312E81","#2B2873","#221F5E","#3730A3","#4338CA","#4F46E5","#6366F1","#818CF8","#A5B4FC","#C7D2FE","#E0E7FF","#E0E7FF","#EEF2FF","#4338CA","#312E81","#8B5CF6","#A78BFA","#ECEDF6","rgba(79,70,229","rgba(99,102,241","rgba(167,139,250","rgba(49,46,129"],
    "Maroon": ["#9B2C48","#912843","#84233C","#A8385A","#BE4D6E","#B23A5A","#C9557A","#DB7C98","#EBA9BC","#F5CFDA","#FBE3EA","#FDECF1","#FFF5F8","#9B2C48","#6E1F33","#D9668A","#F6C667","#F3F4F6","rgba(178,58,90","rgba(201,85,122","rgba(246,198,103","rgba(155,44,72"],
}
TEMA_DEF = "Maroon"
if st.session_state.get("tema") not in TEMA: st.session_state["tema"] = TEMA_DEF
_TM = dict(zip(KEYS, TEMA[st.session_state["tema"]]))
def themed(x): return re.sub("|".join(re.escape(k) for k in KEYS), lambda m: _TM[m.group(0).upper() if m.group(0).startswith("#") else m.group(0)], x, flags=re.I)
NAVY, BLUE, SKY = _TM["#0B3B75"], _TM["#2563EB"], _TM["#60A5FA"]
DNC = "#4F46E5"  # warna status "di bawah BKB" (tetap, tidak ikut tema)
 
pio.templates["wireq"] = go.layout.Template(pio.templates["plotly_white"])
pio.templates["wireq"].layout.update(font=dict(family=FONT, size=11.5, color="#334155"), title=dict(font=dict(size=14, color=INK), x=0.02, xanchor="left", y=0.97),
                                     colorway=[BLUE, ORANGE, GREEN, TEAL, VIOLET], xaxis=dict(gridcolor="#EEF2F6", linecolor="#CBD5E1"), yaxis=dict(gridcolor="#EEF2F6", linecolor="#CBD5E1", zerolinecolor="#E2E8F0"),
                                     hoverlabel=dict(bgcolor="#fff", bordercolor="#CBD5E1", font=dict(family=FONT, color=INK)), plot_bgcolor="#fff", paper_bgcolor="#fff", separators=",.")
pio.templates.default = "wireq"
 
st.markdown(themed("""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
:root{--ink:#1F2A44;--txt:#334155;--mut:#64748B;--line:#E3E7ED;--soft:#F7F8FA;--shadow:0 1px 2px rgba(16,24,40,.04),0 1px 3px rgba(16,24,40,.06)}
html,body,.stApp,[data-testid="stMarkdownContainer"],button,input,textarea,select{font-family:Inter,'Segoe UI',Roboto,sans-serif}
.stApp{background:#E9EEF5}
#MainMenu,footer,[data-testid="stToolbar"],[data-testid="stDecoration"]{visibility:hidden;height:0}
[data-testid="stHeader"]{background:transparent;height:0}
.block-container{padding:1.6rem 2.4rem 3rem;max-width:1680px}
@media (max-width:900px){.block-container{padding:1rem 1rem 2rem}}
[data-testid="stVerticalBlock"]{gap:1.1rem}
[data-testid="stHorizontalBlock"]{gap:1.1rem}
[data-testid="stWidgetLabel"] *{color:var(--txt)!important;font-weight:600;font-size:12.5px}
[data-testid="stMarkdownContainer"] p,[data-testid="stMarkdownContainer"] li{color:var(--ink)}
[data-baseweb="select"]>div,[data-baseweb="input"]>div,[data-baseweb="base-input"],[data-baseweb="textarea"]{background:#fff!important;border-color:#D5DBE3!important;border-radius:8px!important}
[data-baseweb="select"] *,[data-baseweb="input"] input,[data-baseweb="textarea"] textarea{color:var(--ink)!important}
[data-testid="stExpander"]{background:#fff;border:1px solid var(--line);border-radius:12px;box-shadow:var(--shadow)}
[data-testid="stExpander"] summary *{color:var(--ink)!important;font-weight:600}
[data-testid="stPlotlyChart"]{background:#fff;border:1px solid var(--line);border-radius:12px;padding:10px 10px 6px;box-shadow:var(--shadow)}
[data-testid="stAlert"]{border-radius:10px}
[data-testid="stBaseButton-primary"]{background:#0B3B75;border:0;color:#fff;font-weight:600;letter-spacing:.3px;border-radius:8px;padding:.55rem 1.4rem}
[data-testid="stBaseButton-primary"]:hover{background:#0E4A93}
[data-testid="stBaseButton-primary"] *{color:#fff!important}
[data-testid="stBaseButton-secondary"],[data-testid="stDownloadButton"] button{background:#fff;border:1px solid #D5DBE3;border-radius:8px;color:var(--ink);font-weight:600}
[data-testid="stBaseButton-secondary"] *,[data-testid="stDownloadButton"] button *{color:var(--ink)!important}
[data-testid="stBaseButton-secondary"]:hover,[data-testid="stDownloadButton"] button:hover{border-color:#0B3B75}
[data-testid="stSegmentedControl"] button p{font-size:12.5px!important}
 
/* ---------- sidebar */
[data-testid="stSidebar"]{background:#0B3B75;border-right:0;min-width:248px!important;max-width:248px!important}
[data-testid="stSidebar"] *{color:#E0ECFF}
[data-testid="stSidebar"] div[role="radiogroup"]{gap:4px;width:100%;display:flex;flex-direction:column;align-items:stretch}
[data-testid="stSidebar"] [data-testid="stRadioOption"]{width:100%!important;box-sizing:border-box;margin:0!important}
[data-testid="stSidebar"] div[role="radiogroup"] label{display:flex!important;width:100%!important;background:transparent;border:0;border-left:3px solid transparent;border-radius:6px;padding:10px 12px;transition:background .15s}
[data-testid="stSidebar"] div[role="radiogroup"] label:hover{background:rgba(255,255,255,.08)}
[data-testid="stSidebar"] [data-baseweb="radio"]>div:first-child,[data-testid="stSidebar"] [data-testid="stRadioOption"]>div>div:not([data-testid="stMarkdownContainer"]){display:none!important}
[data-testid="stSidebar"] div[role="radiogroup"] label [data-testid="stMarkdownContainer"] p{color:#E0ECFF!important;font-size:13.5px;font-weight:500}
[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked){background:rgba(255,255,255,.14);border-left-color:#fff}
[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) [data-testid="stMarkdownContainer"] p{color:#fff!important;font-weight:700}
[data-testid="stSidebar"] [data-testid="stExpander"]{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.16);box-shadow:none}
[data-testid="stSidebar"] [data-testid="stExpander"] summary *{color:#fff!important}
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] *{color:#E0ECFF!important}
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"]{background:rgba(255,255,255,.08);border:1px dashed rgba(255,255,255,.35)}
[data-testid="stSidebar"] [data-testid="stSelectbox"] input,[data-testid="stSidebar"] [data-testid="stSelectbox"] button,[data-testid="stSidebar"] [data-testid="stSelectbox"] path{color:#1F2A44!important;-webkit-text-fill-color:#1F2A44!important}
.sb-logo{display:flex;align-items:center;gap:12px;margin:4px 0 22px;padding:6px 2px 18px;border-bottom:1px solid rgba(255,255,255,.16)}
.sb-logo .ic{flex:0 0 40px;height:40px;border-radius:8px;background:#fff;color:#0B3B75!important;display:flex;align-items:center;justify-content:center;font-size:20px;font-weight:800}
.sb-logo .t{font-size:20px;font-weight:800;letter-spacing:3px;color:#fff!important;line-height:1}
.sb-logo .s{font-size:9.5px;font-weight:600;letter-spacing:1px;color:#E0ECFF!important;margin-top:4px;opacity:.85}
.sb-h{font-size:10.5px;letter-spacing:1.6px;font-weight:700;margin:2px 2px 8px;color:#E0ECFF!important;opacity:.7}
.sb-foot{margin-top:20px;padding-top:14px;border-top:1px solid rgba(255,255,255,.16);font-size:12px;line-height:1.9;opacity:.9}
.sb-foot b{color:#fff!important}
 
/* ---------- header halaman */
.st-key-hdr{background:#0B3B75;border-radius:12px;padding:16px 22px 16px 24px;box-shadow:var(--shadow)}
.st-key-hdr [data-testid="stWidgetLabel"] *{color:#E0ECFF!important;font-size:11.5px!important;font-weight:600!important}
.st-key-hdr [data-baseweb="select"]>div{min-height:36px;border-radius:7px!important}
.st-key-hdr [data-testid="stBaseButton-secondary"]{background:#fff;border:0;font-weight:600}
.st-key-hdr [data-baseweb="input"]>div{border-radius:7px!important}
.ht{font-size:24px;font-weight:700;color:#fff;letter-spacing:.1px;line-height:1.2}.hs{font-size:12.5px;color:#E0ECFF;margin-top:4px;opacity:.9}
 
/* ---------- judul bagian */
.sec{display:flex;align-items:baseline;gap:10px;margin:22px 0 2px;padding-bottom:8px;border-bottom:1px solid var(--line)}
.sec .no{font-size:12px;font-weight:700;color:#0B3B75;letter-spacing:.5px}
.sec .tt{font-size:16.5px;font-weight:700;color:var(--ink)}
.sec .sub2{font-size:12.5px;font-weight:400;color:var(--mut);margin-left:auto}
 
/* ---------- kartu KPI */
.kgrid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:16px}
@media (max-width:1300px){.kgrid{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (max-width:800px){.kgrid{grid-template-columns:repeat(2,minmax(0,1fr))}}
.kc{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px 18px 10px;box-shadow:var(--shadow);border-top:3px solid var(--c)}
.kc .kt{font-size:11.5px;color:var(--mut);font-weight:600;letter-spacing:.5px;text-transform:uppercase;min-height:30px;line-height:1.35}
.kc .kv{font-size:26px;font-weight:700;color:var(--ink);letter-spacing:-.3px;font-variant-numeric:tabular-nums;line-height:1.15;margin-top:6px}
.kc .kv.sm{font-size:19px}
.kc .kd{font-size:11.5px;font-weight:600;margin-top:6px;line-height:1.4}.kd.good{color:#15803D}.kd.bad{color:#BE123C}.kd.neu{color:var(--mut)}
.kc svg{display:block;margin-top:8px}
 
/* ---------- kartu konten */
.pc{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px 18px;box-shadow:var(--shadow)}
.pc h3{font-size:14px!important;font-weight:700;color:var(--ink)!important;margin:0 0 10px!important;padding:0!important}
.igrid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
@media (max-width:1100px){.igrid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:700px){.igrid{grid-template-columns:1fr}}
.ins{background:#fff;border:1px solid var(--line);border-left:3px solid var(--c);border-radius:10px;padding:12px 16px;box-shadow:var(--shadow);font-size:13px;line-height:1.55;color:var(--txt)}
.ins .k{display:block;font-size:11px;font-weight:700;letter-spacing:.6px;text-transform:uppercase;color:var(--mut);margin-bottom:4px}
.ins b{color:var(--ink)}
.par .r{display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid #EEF1F5;font-size:13px;color:var(--txt)}.par .r:last-child{border-bottom:0}.par .r b{color:var(--ink);font-variant-numeric:tabular-nums}
.cap{color:var(--mut);font-size:12.5px;line-height:1.55;margin:4px 2px}
.ez{background:var(--soft);border:1px solid var(--line);border-radius:10px;padding:10px 14px;color:var(--txt);font-size:12.5px;line-height:1.6}
.ez b.lb{color:var(--ink);margin-right:4px}
.st-key-qnav{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px 18px;box-shadow:var(--shadow);gap:.5rem!important}
.st-key-qnav .qh{font-size:14px;font-weight:700;color:var(--ink)}.st-key-qnav .qs{font-size:11px;letter-spacing:.6px;text-transform:uppercase;font-weight:600;color:var(--mut);margin:8px 0 8px}
.st-key-qnav .ql a{display:flex;align-items:center;padding:8px 10px;margin:2px 0;border-radius:7px;color:var(--ink)!important;text-decoration:none!important;font-size:13px;font-weight:500}
.st-key-qnav .ql a:hover{background:var(--soft);color:#0B3B75!important}.st-key-qnav .ql a em{margin-left:auto;font-style:normal;color:var(--mut)}
 
/* ---------- tabel */
.tblwrap{overflow:auto;background:#fff;border:1px solid var(--line);border-radius:12px;box-shadow:var(--shadow)}
.tbl{border-collapse:collapse;width:100%;font-size:12.5px;color:var(--ink);font-variant-numeric:tabular-nums}
.tbl th{position:sticky;top:0;z-index:1;background:#1F2A44;color:#fff;padding:10px 10px;white-space:nowrap;text-align:left;font-size:11.5px;font-weight:600}
.tbl td{padding:8px 10px;border-bottom:1px solid #EEF1F5;color:var(--ink)}.tbl tr:nth-child(even) td{background:#FAFBFC}.tbl tr:hover td{background:#F2F4F7}
.tbl tr.hl td{background:#FEF6E0!important;font-weight:600}
.tcap{font-size:14px;font-weight:700;color:var(--ink);padding:14px 14px 8px;background:#fff;position:sticky;left:0}
.dbar{position:relative;padding:2px 6px;border-radius:4px;overflow:hidden;white-space:nowrap}.dbar i{position:absolute;left:0;top:0;bottom:0;border-radius:4px;z-index:0}.dbar span{position:relative;z-index:1}
.badge{display:inline-block;border-radius:5px;padding:3px 8px;font-size:11.5px;font-weight:600;white-space:nowrap}
.b-ok{background:#E7F6EC;color:#15803D}.b-up{background:#FDECEF;color:#BE123C}.b-dn{background:#ECEEFD;color:#3730A3}.b-x{background:#F1F5F9;color:#64748B}
 
/* ---------- panduan, rekomendasi, kamus */
.hero{background:#0B3B75;border-radius:14px;padding:36px 40px;color:#fff;box-shadow:var(--shadow)}
.hero .sub{letter-spacing:2px;font-size:11.5px;color:#E0ECFF;font-weight:600;opacity:.85}
.hero h1{font-size:40px;letter-spacing:6px;margin:6px 0 0;color:#fff!important;font-weight:800;padding:0!important}
.hero .tag{font-size:17px;margin-top:12px;font-weight:600;color:#fff}.hero p{max-width:780px;color:#E0ECFF;margin-top:8px;line-height:1.65;font-size:14px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}
.card{background:#fff;border:1px solid var(--line);border-radius:12px;padding:18px 20px;box-shadow:var(--shadow);height:100%;box-sizing:border-box}
.card h4{margin:0 0 6px;color:var(--ink);font-size:14.5px;font-weight:700;padding:0!important}.card p{margin:0;color:var(--txt);font-size:13px;line-height:1.6}
.step .no{display:inline-block;color:#0B3B75;font-size:11px;font-weight:700;letter-spacing:.8px;margin-bottom:6px}
.box{border-left:3px solid;border-radius:10px;padding:12px 16px;background:#fff;border-top:1px solid var(--line);border-right:1px solid var(--line);border-bottom:1px solid var(--line);color:var(--txt);line-height:1.65;box-shadow:var(--shadow);font-size:13.5px}
.formula{background:var(--soft);border:1px solid var(--line);border-radius:10px;padding:10px 16px;color:var(--ink);font-size:12.5px;line-height:1.75}
.gl{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px}
.gl div{background:var(--soft);border:1px solid var(--line);border-radius:10px;padding:10px 14px;font-size:12.5px;color:var(--txt);line-height:1.55}.gl b{color:var(--ink)}
.rk{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px 18px;box-shadow:var(--shadow);border-top:3px solid var(--c)}
.rk h4{margin:0 0 10px;font-size:14.5px;color:var(--ink);display:flex;align-items:center;gap:8px;padding:0!important}.rk ul{margin:0;padding-left:18px}.rk li{font-size:13px;color:var(--txt);line-height:1.55;margin-bottom:6px}
.rk .who{font-size:11.5px;color:var(--mut);margin-top:8px;padding-top:8px;border-top:1px solid #EEF1F5}.pri{background:#FDECEF;color:#BE123C;border-radius:4px;padding:2px 7px;font-size:10px;font-weight:700;letter-spacing:.5px}
.kpi{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px 16px;box-shadow:var(--shadow);border-top:3px solid var(--c)}
.kpi .ic{display:none}.kpi .l{font-size:11px;color:var(--mut);letter-spacing:.6px;text-transform:uppercase;font-weight:600}.kpi .v{font-size:22px;font-weight:700;color:var(--ink)}.kpi .v.sm{font-size:17px}.kpi .s{font-size:12px;color:var(--mut)}
</style>"""), unsafe_allow_html=True)
 
FAKTOR = 4926 / 30; CAT = ["KTC", "K-", "UC", "BC"]; K = len(CAT); D_W = np.ones(K)   # bobot d_i = 1 (tanpa tingkat keparahan)
ALPHA = 0.0027                                                                          # peluang salah alarm (setara 3 sigma)
Z_SIDAK = norm.ppf((1 - ALPHA) ** (1 / (K + 1)))                                         # c = Φ⁻¹[(1−α)^(1/(k+1))] = 3,2685 (Cozzucoli Pers. 9 & 16)
AB = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
MON = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
MI = dict(jan=0, feb=1, mar=2, apr=3, mei=4, may=4, jun=5, jul=6, agu=7, aug=7, sep=8, okt=9, oct=9, nov=10, des=11, dec=11)
DEMO = [["Jan 2024",1,1142605,1806,0,1205,0],["Feb 2024",1,882406,1221,419,0,0],["Mar 2024",1,882329,677,0,0,0],["Apr 2024",1,598873,0,0,0,547],["Mei 2024",1,926591,3100,0,584,0],["Jun 2024",1,866858,622,0,789,0],["Jul 2024",1,1055019,0,670,688,0],["Agu 2024",1,1017862,568,0,1848,626],["Sep 2024",1,909643,1379,1128,598,0],["Okt 2024",1,1135519,636,0,1924,694],["Nov 2024",1,978176,0,1158,637,0],["Des 2024",1,876531,620,610,0,0],["Jan 2025",1,949057,1197,578,0,0],["Feb 2025",1,950099,0,0,1105,0],["Mar 2025",1,997630,0,0,0,536],["Apr 2025",1,772453,0,0,566,679],["Mei 2025",1,952963,0,0,1064,621],["Jun 2025",1,849628,0,0,0,1195],["Jul 2025",1,1168833,1800,647,511,0],["Agu 2025",1,1043728,2537,607,598,0],["Sep 2025",1,998330,1071,0,1294,0],["Nov 2025",2,1031962,596,0,1861,0],["Des 2025",2,784868,0,0,1170,0],["Jan 2026",2,259036,1839,623,559,0],["Feb 2026",2,244298,0,0,1270,0],["Mar 2026",2,227898,595,1185,0,0],["Apr 2026",2,310140,0,0,0,606],["Mei 2026",2,244093,2433,0,1178,0],["Jun 2026",2,248199,1680,1143,1651,0]]
PAGES = ["🏠   User Guide", "📊   Quality Control Analysis"]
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
CAT_NAME = {"KTC": "kepala tidak center", "K-": "kepala kurang", "UC": "ujung cacat", "BC": "badan cacat"}
GLOSS = [("δ̂ⱼ (delta)", "Angka tingkat cacat gabungan bulan itu (keempat jenis cacat dijumlahkan). Makin tinggi, makin banyak cacat."),
         ("GT / CL (garis tengah)", "Rata-rata tingkat cacat ketika proses berjalan normal."),
         ("BKA / UCL (batas kendali atas)", "Batas atas yang masih wajar. Titik di atasnya berarti cacat terlalu banyak dan ada masalah yang perlu dicari."),
         ("BKB / LCL (batas kendali bawah)", "Batas bawah yang masih wajar. Titik di bawahnya berarti cacat jauh lebih sedikit dari biasa; cek apakah ada perbaikan atau salah catat."),
         ("Terkendali", "Titik berada di antara BKB dan BKA: proses berjalan normal, naik-turunnya masih wajar."),
         ("Fase I", "Data awal yang dipakai untuk menentukan batas wajar (BKA, GT, BKB)."),
         ("Fase II", "Data sesudahnya yang dipantau memakai batas dari Fase I."),
         ("Pemetaan ulang", "Bulan Fase I yang keluar batas disisihkan, lalu batas dihitung lagi agar mencerminkan kondisi normal."),
         ("n (ukuran sampel)", "Jumlah paku per pengamatan yang dipakai menghitung lebar batas."),
         ("c (z Šidák)", "Angka pengali lebar batas, supaya alarm palsu tetap kecil walau empat jenis cacat dipantau sekaligus."),
         ("DPMO", "Jumlah cacat per sejuta peluang cacat. Makin kecil makin baik."),
         ("Level sigma", "Nilai kemampuan proses. Makin tinggi makin baik; 6σ berarti hampir tanpa cacat."),
         ("KTC · K- · UC · BC", "Empat jenis cacat paku: kepala tidak center, kepala kurang, ujung cacat, dan badan cacat."),
         ("Diagram fishbone", "Diagram tulang ikan untuk memetakan kemungkinan penyebab masalah menurut 6 kelompok (6M).")]
REKO = {"Paham SOP kurang": "Sosialisasikan ulang SOP dan pasang ringkasan SOP di dekat mesin.",
        "Setting beda-beda": "Buat satu standar setting mesin yang sama untuk semua operator dan shift.",
        "Training kurang": "Jadwalkan pelatihan rutin untuk operator, terutama operator baru.",
        "Fokus operator kurang": "Atur jadwal istirahat dan rotasi kerja agar operator tetap fokus.",
        "Mesin sudah tua": "Susun rencana peremajaan untuk mesin yang paling sering bermasalah.",
        "Komponen rusak": "Sediakan stok suku cadang dan ganti komponen sebelum benar-benar rusak.",
        "Perawatan korektif": "Ubah perawatan dari 'diperbaiki saat rusak' menjadi perawatan terjadwal.",
        "Downtime perbaikan": "Catat penyebab mesin berhenti supaya perbaikan berikutnya lebih cepat.",
        "Struktur kawat beda": "Periksa kawat yang datang sebelum dipakai produksi.",
        "Hasil tarik kurang": "Uji kekuatan tarik kawat secara rutin dan tolak yang tidak sesuai standar.",
        "Ganti supplier": "Tetapkan spesifikasi kawat yang sama untuk semua supplier.",
        "Suplai tak stabil": "Jaga stok cadangan bahan baku agar produksi tidak terganggu.",
        "Setting ulang": "Buat panduan setting ulang mesin yang jelas, langkah demi langkah.",
        "Toleransi bawah": "Tinjau kembali batas toleransi agar sesuai standar produk.",
        "Koordinasi lemah": "Adakan briefing singkat antar-shift dan dengan bagian QC.",
        "Pemeriksaan QC": "Tambah frekuensi pemeriksaan QC pada jam-jam yang rawan cacat.",
        "Interpretasi beda": "Samakan cara menilai cacat dengan contoh foto produk baik dan cacat.",
        "Standar kepala paku": "Tetapkan standar ukuran kepala paku secara tertulis beserta alat ukurnya.",
        "Lembur produksi": "Batasi lembur dan atur pembagian shift agar operator tidak kelelahan.",
        "Pembersihan jarang": "Buat jadwal kebersihan harian untuk mesin dan area kerja.",
        "Debu & kotoran": "Bersihkan mesin dan jalur kawat secara rutin dari debu dan kotoran."}
FB_OWNER = {"Man": "supervisor produksi", "Machine": "bagian maintenance", "Material": "bagian pembelian dan gudang", "Method": "supervisor produksi dan QC", "Measurement": "bagian QC", "Environment": "supervisor produksi dan bagian umum"}
FB_ICON = {"Man": "👷", "Machine": "⚙️", "Material": "🧵", "Method": "📋", "Measurement": "📏", "Environment": "🏭"}
 
def fm(v, d=0): return f"{v:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
def f6(x): return fm(x, 6)
def H(x): st.markdown(x, unsafe_allow_html=True)
def sec(t, sub=""):
    m = re.match(r"([A-Z0-9]+)\.\s*(.*)", t)
    no, tt = (m[1], m[2]) if m else ("", t)
    H('<div class="sec">' + (f'<span class="no">{no}</span>' if no else "") + f'<span class="tt">{tt}</span>' + (f'<span class="sub2">{sub}</span>' if sub else "") + "</div>")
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
def ez(t, lb="Cara membaca:"): H(f'<div class="ez"><b class="lb">{lb}</b>{re.sub(r"[*][*](.+?)[*][*]", r"<b>\1</b>", t)}</div>')
def glossary(expanded=False):
    with st.expander("Kamus istilah: arti BKA, GT, BKB, DPMO, dan lainnya", expanded=expanded):
        H('<div class="gl">' + "".join(f"<div><b>{k_}</b><br>{v_}</div>" for k_, v_ in GLOSS) + "</div>")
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
            fig.add_vrect(x0=i2[0] - 0.5, x1=i2[-1] + 0.5, fillcolor=themed("rgba(59,130,246,.10)"), line_width=0, layer="below")
            fig.add_annotation(x=labels[i2[0]], y=1.0, yref="paper", text="<b>FASE II</b>", showarrow=False, xanchor="left", yanchor="top", xshift=-6, font=dict(color=BLUE, size=11))
        if len(i1) and len(i2): fig.add_annotation(x=labels[i1[0]], y=1.0, yref="paper", text="<b>FASE I</b>", showarrow=False, xanchor="left", yanchor="top", font=dict(color=SLATE, size=11))
    for nm, val, col, dsh in [("BKA", F["BKA"], RED, "dash"), ("GT", F["GT"], GREEN, "solid"), ("BKB", F["BKB"], RED, "dash")]:
        fig.add_trace(go.Scatter(x=[labels[0], labels[-1]], y=[val, val], mode="lines", name=nm, line=dict(color=col, dash=dsh, width=1.8), hoverinfo="skip"))
    # label BKA / GT / BKB di sisi kanan grafik, sejajar ujung garis (digeser sedikit bila terlalu berdekatan)
    lo_, hi_ = min(float(np.nanmin(y)), F["BKB"], 0.0), max(float(np.nanmax(y)), F["BKA"]); span = (hi_ - lo_) * 1.15 or 1.0
    ppx = (height - 150) / span; pos = {nm: val * ppx for nm, val in [("BKA", F["BKA"]), ("GT", F["GT"]), ("BKB", F["BKB"])]}; shift = {"BKA": 0.0, "GT": 0.0, "BKB": 0.0}
    if pos["BKA"] - pos["GT"] < 30: shift["BKA"] = 30 - (pos["BKA"] - pos["GT"])
    if pos["GT"] - pos["BKB"] < 30: shift["BKB"] = -(30 - (pos["GT"] - pos["BKB"]))
    for nm, val, col, sub in [("BKA", F["BKA"], RED, "(UCL)"), ("GT", F["GT"], GREEN, "(CL)"), ("BKB", F["BKB"], RED, "(LCL)")]:
        fig.add_annotation(xref="paper", x=1, xanchor="left", xshift=8, y=val, yref="y", yshift=shift[nm], showarrow=False, align="left",
                           text=f'<b style="color:{col}">{nm}</b> <span style="color:{col};font-weight:700">{sub}</span><br><b>{f6(val)}</b>', font=dict(size=11.5, color=INK))
    col = np.where(up, RED, np.where(dn, DNC, NAVY)); sym = np.where(up | dn, "diamond", "circle")
    st_ = np.where(up, ST_UP, np.where(dn, ST_DN, ST_OK))
    fig.add_trace(go.Scatter(x=labels, y=y, name="δ̂ⱼ", mode="lines+markers", line=dict(color="#94A3B8", width=1.4, dash="dot"),
                             marker=dict(size=np.where(up | dn, 12, 9), color=col, symbol=sym, line=dict(color="#fff", width=1.5)), customdata=st_,
                             hovertemplate="<b>%{x}</b><br>δ̂ = %{y:.6f}<br>%{customdata}<extra></extra>"))
    if rem.any(): fig.add_trace(go.Scatter(x=np.array(labels)[rem], y=y[rem], mode="markers", name="Dikeluarkan dari Fase I", hoverinfo="skip", marker=dict(size=17, symbol="circle-open", color=SLATE, line=dict(width=1.5))))
    if sel is not None and len(sel):
        s_ = [i for i, l in enumerate(labels) if l in set(sel)]
        if s_: fig.add_trace(go.Scatter(x=[labels[i] for i in s_], y=y[s_], mode="markers", name="Periode terpilih", hoverinfo="skip", marker=dict(size=22, symbol="circle-open", color=AMBER, line=dict(width=3))))
    fig.update_layout(title=title, height=height, showlegend=False, margin=dict(l=70, r=130, t=60 if title else 30, b=40), xaxis=dict(type="category", tickangle=-55), yaxis=dict(title="δ̂ⱼ (tingkat cacat gabungan)", tickformat=".4f"), separators=",.")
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
 
 
# ================================================================= state & helper tampilan
def _sync(k): st.session_state[k] = st.session_state["w_" + k]
def wk(k, default):
    """Nilai widget tetap tersimpan walau pindah halaman."""
    st.session_state.setdefault(k, default); st.session_state["w_" + k] = st.session_state[k]
    return dict(key="w_" + k, on_change=_sync, args=(k,))
for c_ in FB_CAT: st.session_state.setdefault(f"fb_{c_}", "\n".join(FB_DEF[c_]))
st.session_state.setdefault("fb_problem", FB_PROBLEM)
def fb_reset():
    st.session_state["fb_problem"] = FB_PROBLEM
    for c in FB_CAT: st.session_state[f"fb_{c}"] = "\n".join(FB_DEF[c])
def fb_clear():
    st.session_state["fb_problem"] = ""
    for c in FB_CAT: st.session_state[f"fb_{c}"] = ""
def causes_now(): return {c: [x.strip() for x in str(st.session_state.get(f"fb_{c}", "")).splitlines() if x.strip()] for c in FB_CAT}
 
def spark(vals, color, h=34):
    v = np.asarray([x for x in vals if np.isfinite(x)], float)
    if len(v) < 2: return f'<svg height="{h}"></svg>'
    w = 200; lo, hi = v.min(), v.max(); rg = (hi - lo) or 1; xs = np.linspace(2, w - 4, len(v)); ys = h - 3 - (v - lo) / rg * (h - 8)
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
    return (f'<svg viewBox="0 0 {w} {h}" width="100%" height="{h}" preserveAspectRatio="none"><polygon points="2,{h} {pts} {w - 4},{h}" fill="{color}" opacity=".13"/>'
            f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2" vector-effect="non-scaling-stroke"/><circle cx="{xs[-1]:.1f}" cy="{ys[-1]:.1f}" r="3.2" fill="{color}"/></svg>')
def squares(stats):
    """Kotak kecil per bulan: hijau = terkendali, merah = di atas BKA, biru = di bawah BKB."""
    return '<div style="display:flex;gap:4px;margin:8px 0 6px">' + "".join(f'<span title="{l}" style="flex:1;height:18px;border-radius:4px;background:{GREEN if s == ST_OK else RED if s == ST_UP else DNC}"></span>' for l, s in stats) + "</div>"
def kcard(label, value, icon, color, delta_html="", foot="", small=False):
    """Kartu KPI sederhana: label, angka, perubahan, grafik mini (ikon tidak ditampilkan)."""
    return (f'<div class="kc" style="--c:{color}"><div class="kt">{label}</div>'
            f'<div class="kv{" sm" if small else ""}">{value}</div><div class="kd">{delta_html}</div>{foot}</div>')
def chg(cur, prev, prev_lab, higher_bad=True, mode="pct", d=1):
    if prev is None or not np.isfinite(prev) or not np.isfinite(cur): return '<span class="neu">tidak ada data bulan sebelumnya</span>'
    diff = cur - prev
    if mode == "pct" and prev != 0: txt = f"{'+' if diff >= 0 else ''}{fm(diff / prev * 100, d)}%"
    else: txt = f"{'+' if diff >= 0 else ''}{fm(diff, d)}"
    cls = "neu" if diff == 0 else ("bad" if (diff > 0) == higher_bad else "good")
    return f'<span class="kd {cls}">{"▲" if diff > 0 else "▼" if diff < 0 else "■"} {txt} vs bulan lalu ({prev_lab})</span>'
def ins(label, color, html): return f'<div class="ins" style="--c:{color}"><span class="k">{label}</span>{html}</div>'
def bold(t): return re.sub(r"[*][*](.+?)[*][*]", r"<b>\1</b>", t)
 
# ================================================================= sidebar: logo, menu, sumber data
PAGES = ["Panduan Pengguna", "Ringkasan Kendali Mutu", "Penyebab & Rekomendasi"]
P_GUIDE, P_SUM, P_CAUSE = PAGES
st.session_state.setdefault("page", PAGES[0])
if st.session_state["page"] not in PAGES: st.session_state["page"] = PAGES[0]
st.sidebar.markdown('<div class="sb-logo"><div class="ic">W</div><div><div class="t">WIREQ</div><div class="s">WIRE QUALITY MONITORING SYSTEM</div></div></div><div class="sb-h">MENU</div>', unsafe_allow_html=True)
page = st.sidebar.radio("Navigasi", PAGES, key="page", label_visibility="collapsed")
with st.sidebar.expander("Sumber data", expanded=False):
    src = st.radio("Sumber", ["Data paku L10 (notebook)", "Upload Excel / CSV", "Input manual"], key="src")
    unit = st.radio("Satuan produksi & cacat", ["kg (164,2 biji/kg)", "biji / unit"], index=0 if src.startswith("Data") else 1, key="u" + src)
    raw = None
    if src.startswith("Data"):
        raw = pd.DataFrame(DEMO, columns=["Periode", "Fase", "Produksi"] + CAT)
    elif src.startswith("Upload"):
        up = st.file_uploader("File (.xlsx / .csv)", type=["xlsx", "xls", "csv"])
        st.caption("Kolom: Periode, Produksi, KTC, K-, UC, BC, Fase (1/2, opsional).")
        if up is not None:
            try: raw = pd.read_csv(up) if up.name.lower().endswith(".csv") else pd.read_excel(up)
            except Exception as e: st.error(f"File tidak dapat dibaca: {e}")
    else:
        tpl = pd.DataFrame({"Periode": pd.Series([None] * 8, dtype="object"), "Fase": pd.Series([1.0] * 8, dtype="float"), "Produksi": pd.Series([None] * 8, dtype="float"), **{c: pd.Series([None] * 8, dtype="float") for c in CAT}})
        raw = st.data_editor(tpl, num_rows="dynamic", key="manual")
st.sidebar.selectbox("Tema warna", list(TEMA), key="tema")
 
# ================================================================= data & perhitungan (dipakai semua halaman)
df = None; errs, warns = [], []
if raw is not None: df, errs, warns = normalize(raw)
if df is None:
    for e in errs: st.error(e)
    if raw is None: st.info("Pilih atau unggah data di panel **Sumber data** (sidebar).")
    st.stop()
for w in warns: st.warning(w)
f = FAKTOR if unit.startswith("kg") else 1.0; uni = "kg" if unit.startswith("kg") else "unit"; ubj = "biji" if uni == "kg" else "unit"
df["N"] = df.n * f; df["D"] = df.d * f
for c in CAT: df[c + "_b"] = df[c] * f
years = sorted(df.y.unique()); last = df.iloc[-1]
DEF = dict(f_yr=int(last.y), f_mo=int(last.m), f_rng="Seluruh periode")
for k_, v_ in DEF.items(): st.session_state.setdefault(k_, v_)
if st.session_state["f_yr"] not in years: st.session_state["f_yr"] = DEF["f_yr"]
def reset_filters():
    for k_, v_ in DEF.items(): st.session_state[k_] = v_
revise = True  # Fase I selalu dipetakan ulang sampai terkendali (sesuai notebook)
M = mpchart(df, revise); F = M["F"]
df["delta"] = M["delta"]; df["Status"] = M["status"]
caps = [capability(r.D, r.N) for r in df.itertuples()]
df["DPMO"] = [c_["dpmo"] for c_ in caps]; df["Sigma"] = [c_["sigma"] for c_ in caps]
n2 = df[df.Fase == 2]; n2_bad = int((n2.Status == ST_UP).sum())
grp = ([("Fase I", df.Fase == 1), ("Fase II", df.Fase == 2)] if df.Fase.nunique() == 2 else []) + [("Keseluruhan", pd.Series(True, index=df.index))]
ring = pd.DataFrame([[nm, df.D[mk].sum(), df.N[mk].sum(), *(lambda c_: [c_["dpu"], c_["dpo"], c_["dpmo"], c_["sigma"], c_["kelas"]])(capability(df.D[mk].sum(), df.N[mk].sum()))] for nm, mk in grp],
                    columns=["Kelompok", f"Total cacat ({ubj})", f"Total produksi ({ubj})", "DPU", "DPO", "DPMO", "Level sigma", "Posisi Tabel 2.1"])
tot_all = df[[c + "_b" for c in CAT]].sum(); tot_all.index = CAT; top_all = tot_all.sort_values(ascending=False)
top2 = list(top_all.index[:2]) if top_all.sum() > 0 else []
mach_first = bool(top2) and set(top2) <= {"KTC", "K-", "UC"}
causes = causes_now()
 
st.sidebar.markdown(f'<div class="sb-foot"><b>{len(df)}</b> bulan data ({df.Periode.iloc[0]} – {df.Periode.iloc[-1]})<br>Fase I: <b>{int((df.Fase == 1).sum())}</b> bulan · Fase II: <b>{len(n2)}</b> bulan<br>PT Surabaya Wire · paku L10</div>', unsafe_allow_html=True)
 
# ================================================================= HALAMAN RINGKASAN KENDALI MUTU
if page == P_SUM:
    with st.container(key="hdr"):
        h = st.columns([2.8, .8, 1, 1.15, .6], vertical_alignment="bottom")
        h[0].markdown('<div class="ht">Ringkasan Kendali Mutu</div><div class="hs">MP Chart (Cozzucoli, 2009) · DPMO · paku L10 PT Surabaya Wire</div>', unsafe_allow_html=True)
        yr = h[1].selectbox("Tahun", years, **wk("f_yr", DEF["f_yr"]))
        mo = h[2].selectbox("Bulan", range(12), format_func=lambda i: MON[i], **wk("f_mo", DEF["f_mo"]))
        rng = h[3].selectbox("Rentang grafik", ["Seluruh periode", "Tahun terpilih"], **wk("f_rng", DEF["f_rng"]))
        h[4].button("Reset", on_click=reset_filters, width="stretch")
    sm = df[(df.y == yr) & (df.m == mo)]; period = f"{AB[mo]} {yr}"
    v = df if rng == "Seluruh periode" else df[df.y == yr]
    i_sel = sm.index[-1] if len(sm) else None
    prev = df.loc[i_sel - 1] if i_sel is not None and i_sel > 0 else None
    hist = df.loc[:i_sel].tail(12) if i_sel is not None else df.tail(12)
 
    # ---- A. 5 kartu KPI (semua dari data)
    sec("A. Status bulan terpilih", f"{period} dibandingkan dengan bulan sebelumnya")
    if len(sm):
        r = sm.iloc[-1]; cs = capability(sm.D.sum(), sm.N.sum()); stt = r.Status
        sc = GREEN if stt == ST_OK else RED if stt == ST_UP else BLUE
        prog = min(r.delta / F["BKA"], 3) / 3 * 100
        k_status = kcard(f"Status kendali · {period}", f'<span style="color:{sc}">{"Terkendali" if stt == ST_OK else stt}</span>', "🛡️", sc,
                         f'<span class="kd neu">δ̂ = {fm(r.delta / F["BKA"], 2)}× BKA</span>',
                         f'<div style="height:8px;border-radius:99px;background:#EEF2F6;margin:12px 0 10px;position:relative"><div style="width:{prog:.1f}%;height:100%;border-radius:99px;background:{sc}"></div><div style="position:absolute;left:33.3%;top:-4px;bottom:-4px;width:2px;background:#0F172A" title="BKA"></div></div>', small=True)
        kp = [kcard("δ̂ bulan ini", f6(r.delta), "📍", BLUE, chg(r.delta, prev.delta if prev is not None else None, prev.Periode if prev is not None else "", True), spark(hist.delta, BLUE)), k_status,
              kcard("DPMO", fm(cs["dpmo"], 1), "🎯", ORANGE, chg(cs["dpmo"], prev.DPMO if prev is not None else None, prev.Periode if prev is not None else "", True), spark(hist.DPMO, ORANGE)),
              kcard("Level sigma", f"{fm(cs['sigma'], 2)}σ", "📶", GREEN, chg(cs["sigma"], prev.Sigma if prev is not None else None, prev.Periode if prev is not None else "", False, mode="abs", d=2), spark(hist.Sigma, GREEN))]
    else:
        kp = [kcard(t_, "–", ic_, c_, f'<span class="kd neu">tidak ada data {period}</span>') for t_, ic_, c_ in [("δ̂ bulan ini", "📍", BLUE), ("Status kendali", "🛡️", SLATE), ("DPMO", "🎯", ORANGE), ("Level sigma", "📶", GREEN)]]
    if len(n2): kp.append(kcard("Bulan di atas BKA · Fase II", f"{n2_bad} <span style='font-size:15px;color:#64748B'>dari {len(n2)}</span>", "🚨", RED, f'<span class="kd neu">{n2.Periode.iloc[0]} – {n2.Periode.iloc[-1]}</span>', squares(zip(n2.Periode, n2.Status))))
    else: kp.append(kcard("Bulan di luar batas", f"{int((df.Status != ST_OK).sum())} <span style='font-size:15px;color:#64748B'>dari {len(df)}</span>", "🚨", RED, "", squares(zip(df.Periode, df.Status))))
    H('<div class="kgrid">' + "".join(kp) + "</div>")
 
    H('<div id="sec-mp"></div>')
    sec("B. Kestabilan proses: MP Chart", "satu titik = satu bulan")
    L_, R_ = st.columns([3.1, 1])
    with L_:
        # ---- MP Chart
        views = ["Fase I & II (batas final)"] + [f"Fase I · pemetaan ke-{s['no']}" + (" (final)" if s is M["steps"][-1] else "") for s in M["steps"]] + (["Fase II"] if len(n2) else [])
        vw = st.segmented_control("Tampilan MP Chart", views, default=views[0], label_visibility="collapsed") or views[0]
        if vw == views[0]:
            st_map = {l: s_ for l, s_ in zip(df.Label, df.Status) if l in M["rem_note"]}
            fig = mp_fig(v.Label, v.delta, F, phase=v.Fase.to_numpy(), sel=sm.Label, st_map=st_map, title="Diagram Multivariat P (MP Chart) · δ̂ per bulan", height=520)
            txt = "Setiap titik = satu bulan. Titik di dalam pita hijau berarti cacat masih wajar; titik merah di atas BKA berarti cacat bulan itu terlalu tinggi." + (f" Di Fase II ada **{n2_bad} dari {len(n2)} bulan** seperti itu." if len(n2) else "")
        elif vw == "Fase II":
            fig = mp_fig(n2.Label, n2.delta, F, sel=sm.Label, title="MP Chart Fase II · memakai batas Fase I final", height=520)
            txt = f"Bulan terbaru dibandingkan dengan patokan Fase I: **{n2_bad} dari {len(n2)} bulan** berada di atas batas atas."
        else:
            s = M["steps"][[i for i, x in enumerate(views) if x == vw][0] - 1]
            fig = mp_fig(df.Label.to_numpy()[s["idx"]], M["delta"][s["idx"]], s["b"], sel=sm.Label, title=f"MP Chart Fase I · pemetaan ke-{s['no']} (m = {s['b']['m']} bulan)", height=520)
            txt = (f"Bulan di luar batas ({', '.join(s['out'])}) disisihkan, lalu batas dihitung ulang dari bulan yang normal." if s["out"] and s is not M["steps"][-1] else "Semua bulan sudah di dalam batas, jadi batas ini dipakai sebagai patokan untuk Fase II.")
        st.plotly_chart(fig, width="stretch", theme=None)
        H(f'<div class="ez"><b class="lb">Cara membaca:</b> {bold(txt)}</div>')
 
    with R_:
        H('<div class="pc par"><h3>Parameter MP Chart</h3>' + "".join(f'<div class="r"><span>{k_}</span><b style="color:{c_}">{x_}</b></div>' for k_, x_, c_ in [
            ("n (Cochran)", fm(M["n"]), INK), ("c = z Šidák", fm(M["z"], 4), INK), ("α", "0,0027", INK), ("BKA", f6(F["BKA"]), RED), ("GT", f6(F["GT"]), GREEN), ("BKB", f6(F["BKB"]), RED), ("Fase I dipakai", f"{F['m']} dari {int((df.Fase == 1).sum())}", INK)])
          + (f'<div class="cap" style="margin:8px 0 0">Dikeluarkan dari Fase I: {", ".join(M["removed"])}</div>' if M["removed"] else "") + "</div>")
        # menu cepat: mengisi ruang kosong kolom kanan & memudahkan pindah bagian
        with st.container(key="qnav"):
            H('<div class="qh">Menu cepat</div><div class="qs">Lompat ke bagian</div><div class="ql">'
              + "".join(f'<a href="#{a_}" target="_self">{t_}<em>›</em></a>' for a_, t_ in [("sec-mp", "MP Chart"), ("sec-ins", "Temuan utama"), ("sec-tbl", "Tabel δ̂ & DPMO per bulan"), ("sec-dpmo", "Rincian DPMO & sigma"), ("sec-gl", "Kamus istilah")])
              + '</div><div class="qs" style="margin-top:12px">Buka halaman</div>')
            st.button("Penyebab & Rekomendasi", width="stretch", on_click=lambda: st.session_state.update(page=P_CAUSE))
            st.button("Panduan Pengguna", width="stretch", on_click=lambda: st.session_state.update(page=P_GUIDE))
 
    H('<div id="sec-ins"></div>')
    sec("C. Temuan utama", "dihitung otomatis dari data")
    # ---- Key insights (bahasa awam, dihitung dari data)
    it = []
    if len(sm):
        r = sm.iloc[-1]
        it.append(ins(f"Status {period}", GREEN if r.Status == ST_OK else RED if r.Status == ST_UP else BLUE, bold(f"Bulan ini " + ("cacat masih dalam batas wajar." if r.Status == ST_OK else "cacat melewati batas atas (BKA), perlu dicari penyebabnya." if r.Status == ST_UP else "cacat di bawah batas bawah, cek apakah ada perbaikan atau salah catat."))))
    if len(n2):
        it.append(ins("Fase II", RED, bold(f" **{n2_bad} dari {len(n2)} bulan** di atas batas atas. Rata-rata δ̂ Fase II **{fm(n2.delta.mean() / F['GT'], 1)}×** garis tengah Fase I.")))
    if top_all.sum() > 0: it.append(ins("Jenis cacat", BLUE, bold(f"Cacat terbanyak: **{top_all.index[0]} ({CAT_NAME[top_all.index[0]]})**, {fm(top_all.iloc[0] / top_all.sum() * 100, 1)}% dari seluruh cacat.")))
    if len(ring) == 3: it.append(ins("Kapabilitas", ORANGE, bold(f"DPMO {'naik' if ring.DPMO[1] > ring.DPMO[0] else 'turun'} dari **{fm(ring.DPMO[0], 1)}** (Fase I) ke **{fm(ring.DPMO[1], 1)}** (Fase II); level sigma {fm(ring['Level sigma'][0], 2)}σ → **{fm(ring['Level sigma'][1], 2)}σ**.")))
    wi = df.delta.idxmax(); it.append(ins("Bulan tertinggi", VIOLET, bold(f"Bulan dengan cacat tertinggi: **{df.Label[wi]}** (δ̂ {f6(df.delta[wi])}, terutama {M['contrib'].loc[wi].idxmax()}).")))
    if mach_first: it.append(ins("Prioritas", TEAL, bold("Prioritas perbaikan: **mesin dan operator** (lihat halaman Penyebab & Rekomendasi).")))
    H('<div class="igrid">' + "".join(it) + "</div>")
    sec("D. Komposisi cacat dan kapabilitas proses")
    # ---- baris grafik kecil
    g1, g2, g3 = st.columns([1, 1, 1.1])
    with g1:
        cm = pd.Series([sm[c + "_b"].sum() for c in CAT], index=CAT) if len(sm) else pd.Series(0.0, index=CAT)
        cmo = cm.sort_values()
        fb = go.Figure(go.Bar(y=[f"{c} " for c in cmo.index], x=cmo.values, orientation="h", marker=dict(color=[CAT_COL[c] for c in cmo.index], cornerradius=4),
                              text=[fm(x_) for x_ in cmo.values], textposition="outside", cliponaxis=False, customdata=[CAT_NAME[c] for c in cmo.index], hovertemplate="%{customdata}: %{x:,.0f}<extra></extra>"))
        fb.update_layout(title=f"Cacat per jenis · {period} ({ubj})", height=300, margin=dict(l=45, r=55, t=45, b=25), xaxis=dict(showgrid=False, visible=False), yaxis=dict(showgrid=False), showlegend=False)
        st.plotly_chart(fb, width="stretch", theme=None)
    with g2:
        fd = go.Figure(go.Pie(labels=CAT, values=tot_all.values, hole=.62, marker=dict(colors=[CAT_COL[c] for c in CAT], line=dict(color="#fff", width=2)), sort=False, rotation=200,
                              textinfo="label+percent", textposition="outside", texttemplate="%{label}<br>%{percent:.1%}", customdata=[CAT_NAME[c] for c in CAT], hovertemplate="%{customdata}<br>%{value:,.0f}<extra></extra>"))
        fd.add_annotation(text=f"<b>{fm(tot_all.sum() / 1e6, 2)} jt</b><br><span style='font-size:10px'>{ubj} cacat</span>", showarrow=False, font=dict(size=13, color=INK))
        fd.update_layout(title="Komposisi cacat · seluruh periode", height=300, margin=dict(l=60, r=60, t=55, b=45), showlegend=False)
        st.plotly_chart(fd, width="stretch", theme=None)
    with g3:
        gs = go.Figure(go.Bar(x=ring.Kelompok, y=ring["Level sigma"], marker=dict(color=[BLUE if k_ == "Fase I" else ORANGE if k_ == "Fase II" else TEAL for k_ in ring.Kelompok], cornerradius=5),
                              text=[f"{fm(x_, 2)}σ<br><span style='font-size:10px'>DPMO {fm(d_, 1)}</span>" for x_, d_ in zip(ring["Level sigma"], ring.DPMO)], textposition="outside", cliponaxis=False, hoverinfo="skip"))
        gs.update_layout(title="Level sigma per kelompok", height=300, margin=dict(l=35, r=15, t=45, b=25), yaxis=dict(range=[0, 6.6], dtick=1, ticksuffix="σ"), showlegend=False, bargap=.45)
        st.plotly_chart(gs, width="stretch", theme=None)
 
    H('<div id="sec-tbl"></div>')
    sec("E. Rincian per bulan")
    # ---- tabel δ̂ per bulan + DPMO per bulan
    t1, t2 = st.columns([1.35, 1])
    with t1:
        mx = float(v.delta.max()) or 1
        rows = ""
        for r_ in v.itertuples():
            col = RED if r_.Status == ST_UP else DNC if r_.Status == ST_DN else GREEN
            pu = M["contrib"].loc[r_.Index].idxmax() if r_.Status != ST_OK else "–"
            rows += (f'<tr{" class=hl" if r_.Label in set(sm.Label) else ""}><td style="white-space:nowrap">{r_.Label}' + (f' <span title="{M["rem_note"][r_.Label]}" style="color:#94A3B8">✂</span>' if r_.Label in M["rem_note"] else "") + f'</td><td>{"I" if r_.Fase == 1 else "II"}</td>'
                     f'<td><div class="dbar"><i style="width:{r_.delta / mx * 100:.1f}%;background:{col}33"></i><span>{f6(r_.delta)}</span></div></td>'
                     f'<td>{fm(r_.DPMO, 1)}</td><td>{badge(r_.Status)}</td><td>{pu}</td></tr>')
        H('<div class="tblwrap" style="max-height:372px"><div class="tcap">Statistik δ̂ per bulan</div><table class="tbl"><thead><tr><th>Periode</th><th>Fase</th><th>δ̂ⱼ</th><th>DPMO</th><th>Status</th><th>Penyumbang</th></tr></thead><tbody>' + rows + "</tbody></table></div>")
    with t2:
        colr = np.where(v.index.isin(sm.index), AMBER, np.where(v.Fase == 2, ORANGE, TEAL))
        cf = go.Figure(go.Bar(x=v.Label, y=v.DPMO, marker=dict(color=colr, cornerradius=3), customdata=v.Sigma, hovertemplate="<b>%{x}</b><br>DPMO = %{y:,.1f}<br>Level sigma = %{customdata:.2f}σ<extra></extra>"))
        top = float(np.nanmax(v.DPMO)) if len(v) else 0
        for thr, lab in TABEL21:
            if top * 0.03 <= thr <= top * 1.4:
                cf.add_hline(y=thr, line=dict(color=GREEN, dash="dot", width=1.2))
                cf.add_annotation(xref="paper", x=0.99, xanchor="right", y=thr, yanchor="bottom", showarrow=False, text=f"batas {lab}: {fm(thr)}", font=dict(color=GREEN, size=10.5), bgcolor="rgba(255,255,255,.85)")
        cf.update_layout(title="DPMO per bulan", height=380, margin=dict(l=50, r=18, t=45, b=60), xaxis=dict(type="category", tickangle=-60, tickfont=dict(size=10)), showlegend=False, bargap=.25)
        st.plotly_chart(cf, width="stretch", theme=None)
    H(f'<div class="ez"><b class="lb">Cara membaca:</b> Tabel: baris kuning = bulan terpilih, panjang batang = besar δ̂, ✂ = bulan Fase I yang dikeluarkan saat pemetaan ulang. Grafik: batang hijau toska = Fase I, oranye = Fase II, kuning = bulan terpilih; makin tinggi batang, makin banyak cacat per sejuta peluang.</div>')
 
    sec("F. Rincian teknis", "untuk pemeriksaan perhitungan")
    # ---- rincian teknis untuk sidang
    with st.expander("Riwayat pemetaan Fase I dan p̄ᵢ per kategori"):
        rw = pd.DataFrame([(s["no"], s["b"]["m"], s["b"]["GT"], s["b"]["BKA"], s["b"]["BKB"], ", ".join(s["out"]) if (s["out"] and s is not M["steps"][-1]) else "-") for s in M["steps"]], columns=["Pemetaan ke-", "Jumlah subgrup", "GT", "BKA", "BKB", "Dikeluarkan"])
        tbl(rw, {"GT": f6, "BKA": f6, "BKB": f6}, h=200)
        pbt = pd.DataFrame({"Kategori": [f"{c} ({CAT_NAME[c]})" for c in CAT], "p̄ᵢ seluruh Fase I": M["pb0"], "n × p̄ᵢ": M["n"] * M["pb0"], "p̄ᵢ Fase I final": F["pb"]})
        tbl(pbt, {"p̄ᵢ seluruh Fase I": lambda x: fm(x, 8), "n × p̄ᵢ": lambda x: fm(x, 2), "p̄ᵢ Fase I final": lambda x: fm(x, 8)}, h=220)
        out = v[["Label", "Fase", "n", "d", "delta", "Status"]].assign(Catatan=lambda x: x.Label.map(M["rem_note"]).fillna(""), BKA=F["BKA"], GT=F["GT"], BKB=F["BKB"])
        st.download_button("Unduh hasil MP Chart (CSV)", out.to_csv(index=False).encode("utf-8"), "wireq_hasil_mpchart.csv", "text/csv")
    H('<div id="sec-dpmo"></div>')
    with st.expander("Rincian DPMO dan level sigma"):
        tbl(ring, {ring.columns[1]: fm, ring.columns[2]: fm, "DPU": lambda x: fm(x, 6), "DPO": lambda x: fm(x, 7), "DPMO": lambda x: fm(x, 1), "Level sigma": lambda x: fm(x, 2)}, h=200)
        per = v[["Label", "D", "N", "DPMO", "Sigma"]].assign(Posisi=lambda x: x.DPMO.map(kelas_tabel21)).rename(columns={"Label": "Periode", "D": f"Cacat ({ubj})", "N": f"Produksi ({ubj})", "Sigma": "Level sigma", "Posisi": "Posisi Tabel 2.1"})
        tbl(per, {f"Cacat ({ubj})": fm, f"Produksi ({ubj})": fm, "DPMO": lambda x: fm(x, 1), "Level sigma": lambda x: fm(x, 2)}, lambda r: r["Periode"] in set(sm.Label), 320)
        st.download_button("Unduh perhitungan DPMO (CSV)", per.to_csv(index=False).encode("utf-8"), "wireq_dpmo.csv", "text/csv")
    H('<div id="sec-gl"></div>')
    glossary()
 
# ================================================================= HALAMAN PENYEBAB & REKOMENDASI
elif page == P_CAUSE:
    with st.container(key="hdr"):
        h = st.columns([2.5, 1.9, .75, .75], vertical_alignment="bottom")
        h[0].markdown('<div class="ht">Penyebab & Rekomendasi</div><div class="hs">Fishbone 6M (hasil wawancara) · pola cacat per jenis dari data</div>', unsafe_allow_html=True)
        problem = h[1].text_input("Masalah utama (kepala ikan)", placeholder="mis. Cacat paku L10", **wk("fb_problem", FB_PROBLEM))
        h[2].button("Isian awal", on_click=fb_reset, width="stretch"); h[3].button("Kosongkan", on_click=fb_clear, width="stretch")
    causes = causes_now(); n_c = sum(len(x) for x in causes.values())
    mxn = max(len(causes[c_]) for c_ in FB_CAT); bigs = [c_ for c_ in FB_CAT if len(causes[c_]) == mxn and mxn > 0]; big = ", ".join(bigs) if bigs else "–"
    p1 = df[df.Fase == 1][CAT].div(df[df.Fase == 1].n, axis=0).mean() if (df.Fase == 1).any() else None
    p2 = df[df.Fase == 2][CAT].div(df[df.Fase == 2].n, axis=0).mean() if len(n2) else None
    ratio = (p2 / pd.Series(F["pb"], index=CAT)).replace([np.inf], np.nan) if p2 is not None else None
    n_bad = len(M["removed"]) + n2_bad
    kp = [kcard("Penyebab tercatat", f"{n_c}", "📝", BLUE, f'<span class="kd neu">dari {sum(1 for c_ in FB_CAT if causes[c_])} kelompok 6M</span>'),
          kcard("Kelompok terbanyak", big, "🧩", VIOLET, f'<span class="kd neu">masing-masing {mxn} penyebab</span>' if len(bigs) > 1 else f'<span class="kd neu">{mxn} penyebab</span>', small=True),
          kcard("Jenis cacat dominan", f"{top_all.index[0]}" if top2 else "–", "", ORANGE, f'<span class="kd neu">{CAT_NAME[top_all.index[0]]} · {fm(top_all.iloc[0] / top_all.sum() * 100, 1)}%</span>' if top2 else ""),
          kcard("Bulan bermasalah", f"{n_bad}", "🚨", RED, f'<span class="kd neu">{len(M["removed"])} di Fase I · {n2_bad} di Fase II</span>'),
          kcard("Kenaikan terbesar Fase II", f"{ratio.idxmax()} {fm(ratio.max(), 1)}×" if ratio is not None and ratio.notna().any() else "–", "📈", TEAL, '<span class="kd neu">rata-rata p̂ Fase II ÷ p̄ Fase I final</span>', small=True)]
    sec("A. Ringkasan penyebab cacat")
    H('<div class="kgrid">' + "".join(kp) + "</div>")
    pm = df[CAT].div(df.n, axis=0) * 100   # proporsi cacat per jenis per bulan (%)
    sec("B. Diagram fishbone (sebab-akibat)", "hasil wawancara, dapat diubah")
    L_, R_ = st.columns([3.1, 1])
    with L_:
        with st.expander("Isi penyebab per kategori (6M), satu penyebab per baris", expanded=False):
            for row in (FB_CAT[:3], FB_CAT[3:]):
                cols = st.columns(3)
                for col_, c_ in zip(cols, row): col_.text_area(c_, height=120, placeholder="Satu penyebab per baris", **wk(f"fb_{c_}", "\n".join(FB_DEF[c_])))
        causes = causes_now()
        st.plotly_chart(fishbone_fig(problem, causes), width="stretch", theme=None, config={"displaylogo": False, "toImageButtonOptions": {"filename": "fishbone_wireq", "scale": 2}})
        H('<div class="ez"><b class="lb">Cara membaca:</b> Diagram dibaca dari kanan ke kiri: kotak di kanan adalah masalahnya, dan setiap tulang berisi kemungkinan penyebab dari satu kelompok (manusia, mesin, bahan, cara kerja, pengukuran, lingkungan). Penyebab ini hasil wawancara dan berlaku untuk proses secara umum, bukan per bulan.</div>')
    with R_:
        it = []
        if top2: it.append(ins("Jenis cacat", ORANGE, bold(f"**{top2[0]}** dan **{top2[1]}** menyumbang **{fm(top_all[top2].sum() / top_all.sum() * 100, 1)}%** dari seluruh cacat.")))
        if mach_first: it.append(ins("Prioritas", BLUE, bold("Cacat terbanyak ada di bagian kepala/ujung paku yang dibentuk mesin, jadi kelompok **Machine** dan **Man** diprioritaskan.")))
        if ratio is not None and ratio.notna().any(): it.append(ins("Fase II", RED, bold(f"Di Fase II, proporsi **{ratio.idxmax()}** rata-rata **{fm(ratio.max(), 1)}×** nilai Fase I final; " + (f"**{ratio.idxmin()}** paling stabil ({fm(ratio.min(), 1)}×)." if ratio.notna().sum() > 1 else ""))))
        mk = pm.stack().idxmax(); it.append(ins("Bulan tertinggi", VIOLET, bold(f"Proporsi tertinggi: **{mk[1]}** pada **{df.Label[mk[0]]}** ({fm(pm.stack().max(), 3)}%).")))
        if n_c: it.append(ins("Fishbone", TEAL, bold(f"**{n_c} penyebab** tercatat dari wawancara; terbanyak di kelompok **{big}**.")))
        H('<div class="pc"><h3>Temuan utama</h3><div class="igrid" style="grid-template-columns:1fr;gap:10px">' + "".join(it) + "</div></div>")
        fbt = pd.DataFrame([(c_, x) for c_ in FB_CAT for x in causes[c_]], columns=["Kategori", "Penyebab"])
        if len(fbt): st.download_button("Unduh daftar penyebab (CSV)", fbt.to_csv(index=False).encode("utf-8"), "wireq_fishbone.csv", "text/csv", width="stretch")
    sec("C. Pola cacat per jenis per bulan")
    # heatmap proporsi cacat per jenis per bulan (dari data)
    pm = df[CAT].div(df.n, axis=0) * 100
    hm = go.Figure(go.Heatmap(z=pm.T.values, x=df.Label, y=[f"{c} " for c in CAT], colorscale=[[0, "#F8FAFC"], [.25, "#FDE68A"], [.6, "#F97316"], [1, "#B91C1C"]], xgap=2, ygap=2,
                              colorbar=dict(title="%", thickness=10),
                              hovertemplate="%{x} · %{y}: %{z:.4f}%<extra></extra>"))
    if len(n2): hm.add_vline(x=len(df) - len(n2) - 0.5, line=dict(color=NAVY, width=2, dash="dot"))
    hm.update_layout(title="Proporsi cacat per jenis per bulan (p̂ᵢⱼ, %)", height=290, margin=dict(l=50, r=10, t=45, b=60), xaxis=dict(type="category", tickangle=-60, tickfont=dict(size=10)))
    st.plotly_chart(hm, width="stretch", theme=None)
    H('<div class="ez"><b class="lb">Cara membaca:</b> Makin gelap kotaknya, makin besar persentase cacat jenis itu pada bulan tersebut. Garis putus-putus memisahkan Fase I dan Fase II.</div>')
    sec("D. Rekomendasi perbaikan", "disusun dari diagram fishbone")
    order = (["Machine", "Man", "Material", "Method", "Measurement", "Environment"] if mach_first else FB_CAT); pri = {"Machine", "Man"} if mach_first else set()
    capt((f"Jenis cacat terbanyak adalah {top2[0]} ({CAT_NAME[top2[0]]}) dan {top2[1]} ({CAT_NAME[top2[1]]}), sehingga kelompok Machine dan Man ditandai prioritas. " if mach_first else "") + "Rekomendasi ini saran awal dari hasil wawancara dan perlu dikonfirmasi bersama QC; penanggung jawab dapat disesuaikan dengan struktur perusahaan.")
    pal_ = dict(zip(FB_CAT, [BLUE, TEAL, VIOLET, "#D97706", "#DB2777", "#0891B2"])); cards_ = []
    for c_ in order:
        if not causes[c_]: continue
        items = "".join(f"<li>{REKO.get(x, f'Cari solusi untuk “{x}” bersama {FB_OWNER[c_]}.')}</li>" for x in causes[c_])
        cards_.append(f'<div class="rk" style="--c:{pal_[c_]}"><h4>{c_}' + (' <span class="pri">PRIORITAS</span>' if c_ in pri else "") + f'</h4><ul>{items}</ul><div class="who">Penanggung jawab: {FB_OWNER[c_]}</div></div>')
    if cards_: H('<div class="grid" style="grid-template-columns:repeat(3,1fr)">' + "".join(cards_) + "</div>")
    else: st.info("Isi penyebab pada diagram fishbone untuk melihat rekomendasi.")
 
# ================================================================= HALAMAN PANDUAN (halaman pembuka)
else:
    H('<div class="hero"><div class="sub">PT SURABAYA WIRE · PAKU KAWAT BAJA L10</div><h1>WIREQ</h1>'
      '<div class="tag">Wire Quality Monitoring System</div>'
      f'<p>Dashboard untuk memantau kualitas produksi paku L10: apakah tingkat cacat setiap bulan masih wajar, seberapa baik kemampuan proses, '
      f'dan penyebab cacat apa yang perlu diperbaiki. Data yang sedang dipakai: {len(df)} bulan ({df.Periode.iloc[0]} – {df.Periode.iloc[-1]}).</p></div>')
    st.button("Mulai analisis  →", type="primary", on_click=lambda: st.session_state.update(page=P_SUM))
 
    sec("A. Tujuan dashboard")
    H('<div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(260px,1fr))">' + "".join(card(t, p) for t, p in [
        ("Memantau kestabilan proses", "Mengetahui bulan mana yang tingkat cacatnya masih wajar dan bulan mana yang melewati batas kendali."),
        ("Mengukur kapabilitas proses", "Menilai seberapa baik proses produksi dengan DPMO (cacat per sejuta peluang) dan level sigma."),
        ("Menelusuri penyebab cacat", "Memetakan penyebab cacat dengan diagram fishbone sebagai dasar perbaikan bersama QC.")]) + "</div>")
 
    sec("B. Langkah penggunaan")
    H('<div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(190px,1fr))">' + "".join(card(f'<span class="no">LANGKAH {i}</span><br>{t}', p, "step") for i, (t, p) in enumerate([
        ("Siapkan data", "Data paku L10 sudah termuat. Untuk data lain, buka panel Sumber data di sidebar."),
        ("Buka halaman analisis", "Pilih Ringkasan Kendali Mutu pada menu di sidebar, atau tekan tombol Mulai analisis."),
        ("Pilih periode", "Atur Tahun dan Bulan pada bagian atas halaman Ringkasan."),
        ("Baca hasil", "Lihat kartu status, MP Chart, temuan utama, DPMO, dan tabel per bulan."),
        ("Telusuri penyebab", "Buka halaman Penyebab & Rekomendasi untuk diagram fishbone dan saran perbaikan.")], 1)) + "</div>")
 
    sec("C. Sumber data", "diatur dari panel Sumber data di sidebar")
    H('<div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(260px,1fr))">' + "".join(card(t, p) for t, p in [
        ("Data bawaan", f"Data produksi dan cacat paku L10 ({len(df)} bulan) sudah termuat otomatis. Satuan kg dikonversi ke biji (164,2 biji per kg)."),
        ("Unggah Excel / CSV", "Pilih Upload Excel / CSV, lalu unggah file. Kolom yang dibutuhkan: Periode, Produksi, KTC, K-, UC, BC, dan Fase (1 atau 2, opsional)."),
        ("Input manual", "Pilih Input manual, lalu isi tabel langsung di sidebar. Fase I minimal berisi 6 bulan data.")]) + "</div>")
 
    sec("D. Navigasi halaman", "menu utama ada di sidebar kiri")
    n1, n2c, n3 = st.columns(3)
    with n1:
        H(card("Panduan Pengguna", "Halaman ini: tujuan, cara pakai, sumber data, dan penjelasan metode."))
    with n2c:
        H(card("Ringkasan Kendali Mutu", "Status bulan terpilih, MP Chart, temuan utama, komposisi cacat, DPMO, dan level sigma."))
        st.button("Buka Ringkasan Kendali Mutu", width="stretch", on_click=lambda: st.session_state.update(page=P_SUM), key="go_sum")
    with n3:
        H(card("Penyebab & Rekomendasi", "Diagram fishbone 6M, pola cacat per bulan, dan rekomendasi perbaikan."))
        st.button("Buka Penyebab & Rekomendasi", width="stretch", on_click=lambda: st.session_state.update(page=P_CAUSE), key="go_cause")
 
    sec("E. Metode analisis", "dijelaskan dengan bahasa sehari-hari")
    H('<div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(280px,1fr))">' + "".join(card(t, p) for t, p in [
        ("MP Chart (Diagram Multivariat P)", "Peta kendali yang memantau empat jenis cacat paku (KTC, K-, UC, BC) sekaligus dalam satu grafik. Setiap titik adalah tingkat cacat gabungan (δ̂) satu bulan."),
        ("Garis tengah dan batas kendali", f"Garis tengah (GT / CL) = {f6(F['GT'])} adalah tingkat cacat normal. Bulan di atas batas atas (BKA / UCL) berarti cacatnya terlalu banyak; di bawah batas bawah (BKB / LCL) berarti jauh lebih baik dari biasanya."),
        ("Ukuran sampel", f"Sebanyak {fm(M['n'])} paku dipakai sebagai dasar menghitung lebar batas, supaya batasnya cukup peka menangkap kenaikan cacat."),
        ("Fase I dan Fase II", f"Fase I ({int((df.Fase == 1).sum())} bulan pertama) dipakai untuk menentukan batas wajar; {len(M['removed'])} bulan yang tidak wajar disisihkan dulu. Fase II ({len(n2)} bulan terakhir) lalu dicek dengan batas tersebut."),
        ("DPMO dan level sigma", "DPMO adalah jumlah cacat untuk setiap satu juta peluang cacat, jadi makin kecil makin baik. Level sigma menunjukkan kemampuan proses: makin tinggi makin baik."),
        ("Diagram fishbone", "Memetakan kemungkinan penyebab cacat ke enam kelompok: manusia, mesin, bahan, metode, pengukuran, dan lingkungan.")]) + "</div>")
    glossary()
 
