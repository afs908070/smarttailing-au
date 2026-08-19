"""
SmartTailing-Au — Prototipe Web Platform
ANTAM Hackathon 2026 — Young Mining Innovators (Tema 3: Pengolahan Mineral)
Tim Assalamualaikum ANTAM — Institut Teknologi Sains Bandung (ITSB)

Rekonstruksi prototipe untuk fase finalis (sprint 13 Agu & presentasi 20 Agu).
Angka agregat (total tonase, total Au/Ag terkandung, revenue/opex/capex/ROI
skenario acuan) dijaga konsisten dengan proposal yang sudah disubmit.
Lihat README.md untuk daftar lengkap: mana yang riil, mana yang estimasi
terverifikasi, dan mana yang sintetis/placeholder menunggu data ANTAM.

Sistem desain: palet & tipografi diturunkan dari subjeknya sendiri (sampel
inti batuan, ore, instrumen tambang) — bukan default dashboard generik.
Lihat blok CSS di bawah untuk token warna lengkap.
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import folium
from streamlit_folium import st_folium

st.set_page_config(page_title="SmartTailing-Au", page_icon="⛏️", layout="wide")

# ---------------------------------------------------------------------------
# Design tokens — diturunkan dari subjek (ore/tailing/instrumen tambang),
# bukan palet dashboard generik. Au = gold, Ag = slate-silver, risiko TSF
# pakai earth-tone yang lebih muted daripada merah/hijau/kuning stok.
# ---------------------------------------------------------------------------
STONE = "#1A1613"       # background — basalt gelap, bukan hitam netral
CORE = "#26201A"        # kartu/panel — warna sampel inti batuan
LINE = "#3D342C"        # border/divider tipis
ORE_GOLD = "#C9962C"    # aksen primer (Au)
SLATE_SILVER = "#9FAAB5"  # aksen sekunder (Ag)
PAPER = "#EDE6D8"       # teks utama — putih hangat spt kertas survei
PAPER_DIM = "#A39B8C"   # teks sekunder/caption
MOSS = "#6B8E5A"        # risiko Low
AMBER = "#DB7F17"       # risiko Medium
FAULT = "#DC6659"       # risiko High — dinaikkan dari #B5433A, versi lama gagal WCAG AA (3.28:1)

ACCENT = {"gold": ORE_GOLD, "silver": SLATE_SILVER, "moss": MOSS,
          "amber": AMBER, "fault": FAULT, "paper": PAPER}
RISK_COLOR = {"Low": MOSS, "Medium": AMBER, "High": FAULT}

FONT_SANS = "'IBM Plex Sans', sans-serif"
FONT_MONO = "'IBM Plex Mono', monospace"

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600;700&display=swap');

/* --- FORCE dark palette regardless of OS/browser light-mode or Streamlit's own
   theme toggle. config.toml alone isn't reliable across all environments (e.g. some
   deploy targets, or a user's Settings>Theme override) — this is the real safety net.
   Scoped to Streamlit's OWN native chrome (labels/captions/headers/containers), NOT
   to [data-testid="stMarkdownContainer"] broadly, so it doesn't clobber the specific
   inline accent colors used throughout this file (readout cards, alert boxes, etc.) */
html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"],
[data-testid="stMain"], [data-testid="stBottomBlockContainer"], [data-testid="stToolbar"],
.main, section.main {{
    background-color: {STONE} !important;
    color: {PAPER} !important;
}}
[data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] label,
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p,
[data-testid="stMetricLabel"], [data-testid="stMetricValue"], [data-testid="stMetricDelta"],
[data-testid="stExpander"] summary, [data-testid="stExpander"] p,
[data-testid="stExpander"] span, [data-testid="stTickBarMin"], [data-testid="stTickBarMax"],
[data-testid="stSliderTickBarMin"], [data-testid="stSliderTickBarMax"],
h1, h2, h3, h4, h5, h6, .stSelectbox label, .stSlider label, .stNumberInput label,
[data-baseweb="select"] div, [data-baseweb="input"] input, [data-baseweb="tab"] p {{
    color: {PAPER} !important;
}}
[data-testid="stExpander"] {{ background-color: {CORE} !important; border: 1px solid {LINE} !important; }}
@media (prefers-color-scheme: light) {{
    html, body, .stApp, [data-testid="stAppViewContainer"] {{ background-color: {STONE} !important; color: {PAPER} !important; }}
}}
/* --- end forced dark palette --- */

html, body, [class*="css"] {{ font-family: {FONT_SANS}; }}

.eyebrow {{
    font-family: {FONT_MONO}; font-size: 0.7rem; letter-spacing: 0.12em;
    text-transform: uppercase; color: {ORE_GOLD}; margin-bottom: 2px;
}}
.section-title {{
    font-family: {FONT_SANS}; font-weight: 600; color: {PAPER};
    font-size: 1.15rem; margin-top: 0; margin-bottom: 4px;
}}
.section-caption {{
    color: {PAPER_DIM}; font-size: 0.88rem; margin-bottom: 14px; line-height: 1.5;
}}

.readout-card {{
    background: {CORE}; border: 1px solid {LINE};
    border-top: 3px solid var(--accent, {ORE_GOLD});
    border-radius: 3px; padding: 13px 15px 11px 15px; height: 100%;
}}
.readout-label {{
    font-family: {FONT_MONO}; font-size: 0.66rem; text-transform: uppercase;
    letter-spacing: 0.08em; color: {PAPER_DIM}; margin-bottom: 6px;
}}
.readout-value {{
    font-family: {FONT_MONO}; font-size: 1.55rem; font-weight: 600;
    color: {PAPER}; line-height: 1.15; white-space: nowrap;
}}
.readout-sub {{
    font-family: {FONT_SANS}; font-size: 0.71rem; color: {PAPER_DIM};
    margin-top: 5px; line-height: 1.4;
}}

.alert-card {{
    background: {CORE}; padding: 8px 12px; margin-bottom: 7px; border-radius: 2px;
}}
.alert-title {{
    font-family: {FONT_MONO}; font-weight: 600; color: {PAPER}; font-size: 0.84rem;
}}
.alert-trigger {{
    color: {PAPER_DIM}; font-size: 0.75rem; margin-top: 2px;
}}

hr {{ border-color: {LINE} !important; }}
</style>
""", unsafe_allow_html=True)


def readout(label, value, accent="gold", sub=None):
    color = ACCENT.get(accent, ORE_GOLD)
    sub_html = f'<div class="readout-sub">{sub}</div>' if sub else ""
    return (f'<div class="readout-card" style="--accent:{color}">'
            f'<div class="readout-label">{label}</div>'
            f'<div class="readout-value">{value}</div>{sub_html}</div>')


def section_header(eyebrow, title, caption=None):
    cap = f'<div class="section-caption">{caption}</div>' if caption else '<div style="margin-bottom:8px;"></div>'
    st.markdown(f'<div class="eyebrow">{eyebrow}</div>'
                f'<div class="section-title">{title}</div>{cap}', unsafe_allow_html=True)


def chart_layout(fig, title, height=360):
    fig.update_layout(
        title=dict(text=title.upper(), font=dict(family=FONT_MONO, size=12.5, color=PAPER_DIM), x=0),
        plot_bgcolor=STONE, paper_bgcolor=STONE,
        font=dict(family=FONT_SANS, color=PAPER),
        yaxis=dict(gridcolor=CORE, zeroline=False),
        xaxis=dict(showgrid=False, tickfont=dict(family=FONT_SANS, size=12)),
        height=height, margin=dict(t=46, b=10, l=10, r=10), showlegend=False,
    )
    return fig


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------
REQUIRED_ZONE_COLUMNS = [
    "zone_id", "latitude", "longitude", "tonnage_ton", "grade_au_gpt", "grade_ag_gpt",
    "freeboard_m", "rainfall_24h_mm", "slope_movement_mm",
]


@st.cache_data
def load_zones():
    try:
        zdf = pd.read_csv("data/tsf_zones_synthetic.csv")
    except FileNotFoundError:
        st.error(
            "❌ File `data/tsf_zones_synthetic.csv` tidak ditemukan. Pastikan file data ada "
            "di dalam folder `data/`, dengan nama persis itu — bukan hasil rename manual."
        )
        st.stop()
    missing = [c for c in REQUIRED_ZONE_COLUMNS if c not in zdf.columns]
    if missing:
        st.error(
            f"❌ Kolom berikut tidak ada di file data zona: **{', '.join(missing)}**. "
            f"Kalau baru saja mengganti dengan data riil ANTAM, cek lagi nama kolomnya harus "
            f"persis: `{', '.join(REQUIRED_ZONE_COLUMNS)}` (risk_category dihitung otomatis, "
            f"tidak perlu diisi manual)."
        )
        st.stop()
    if "risk_category" not in zdf.columns:
        st.warning(
            "⚠️ Kolom `risk_category` tidak ada — dihitung ulang otomatis dari freeboard/"
            "hujan/pergerakan lereng memakai ambang batas ilustratif di app ini."
        )
        zdf["risk_category"] = zdf.apply(
            lambda r: "High" if (r.freeboard_m < 0.5 or r.rainfall_24h_mm > 100 or r.slope_movement_mm > 10)
            else ("Medium" if (r.freeboard_m < 1.5 or r.rainfall_24h_mm > 50 or r.slope_movement_mm > 3)
                  else "Low"), axis=1)
    if "au_content_kg" not in zdf.columns:
        zdf["au_content_kg"] = (zdf.tonnage_ton * zdf.grade_au_gpt / 1000).round(2)
    if "ag_content_kg" not in zdf.columns:
        zdf["ag_content_kg"] = (zdf.tonnage_ton * zdf.grade_ag_gpt / 1000).round(2)
    return zdf


df = load_zones()
TOTAL_TONNAGE = df.tonnage_ton.sum()
TOTAL_AU_KG = df.au_content_kg.sum()
TOTAL_AG_KG = df.ag_content_kg.sum()

# ---------------------------------------------------------------------------
# Model functions (dipisah dari UI supaya bisa dites langsung / dipakai ulang)
# ---------------------------------------------------------------------------
METHOD_KEYS = {
    "Tanpa pretreatment (baseline)": "baseline",
    "Roasting (oksidasi)": "roasting",
    "Bioleaching": "bioleaching",
}

# Recovery per KATEGORI diagnostic leach × metode. 4 kategori (representasi ringkas dari
# prosedur 5-tahap asli — lihat expander referensi): 3 di antaranya diisi via slider,
# "sulfida_resisten" (pirit/arsenopirit — kategori dominan Pongkor) dihitung otomatis
# sebagai sisanya, bukan lagi 1 slider tunggal.
DL_CATEGORIES = ["bebas", "sulfida_sedang", "silikat"]  # 3 yang di-input user; resisten = sisa
DL_LABELS = {
    "bebas": "Bebas / gampang larut",
    "sulfida_sedang": "Sulfida labil (mis. pirotit)",
    "silikat": "Terkunci silikat",
    "sulfida_resisten": "Terkunci sulfida resisten (pirit/arsenopirit)",
}
DL_RATE = {
    "bebas":           {"baseline": 90.0,   "roasting": 93.0,   "bioleaching": 91.0},
    "sulfida_sedang":  {"baseline": 45.0,   "roasting": 85.0,   "bioleaching": 80.0},
    "silikat":         {"baseline": 8.0,    "roasting": 15.0,   "bioleaching": 12.0},
    "sulfida_resisten":{"baseline": 24.424, "roasting": 86.718, "bioleaching": 81.365},
}
DL_DEFAULTS = {"bebas": 8.0, "sulfida_sedang": 4.0, "silikat": 3.0}  # resisten default = 85%


def compute_base_recovery_pct(method_key, profile):
    """profile: dict berisi bebas/sulfida_sedang/silikat (persen) — sulfida_resisten
    dihitung otomatis sebagai 100 minus jumlah ketiganya. Recovery dasar = rata-rata
    tertimbang ke-4 kategori. Dikalibrasi supaya pada DL_DEFAULTS, hasil totalnya PERSIS
    30/85/80 sesuai proposal — lihat catatan kalibrasi di README/PANDUAN."""
    resisten = 100.0 - sum(profile.values())
    total = sum(profile[cat] * DL_RATE[cat][method_key] for cat in DL_CATEGORIES)
    total += resisten * DL_RATE["sulfida_resisten"][method_key]
    return total / 100.0


def compute_recovery_pct(method, fine_fraction_pct, cyanide_kg_per_ton, residence_extra_h,
                          dl_profile=None):
    """Base dari profil diagnostic leach 4-kategori, lalu +modifier kecil di sekitar
    parameter acuan tahap sianidasi (fraksi halus 75%, sianida 0,5 kg/ton, waktu tinggal
    +8 jam). Pada profil & parameter acuan, hasil PERSIS 85%/80%/30% sama seperti proposal.
    Koefisien sensitivitas sianidasi di luar titik acuan tetap ILUSTRATIF, menunggu data
    uji metalurgi riil dari mentor di fase sprint."""
    if dl_profile is None:
        dl_profile = DL_DEFAULTS
    method_key = METHOD_KEYS[method]
    base = compute_base_recovery_pct(method_key, dl_profile)
    ff_effect = (fine_fraction_pct - 75) * 0.10
    cn_effect = (cyanide_kg_per_ton - 0.5) * 4.0
    rt_effect = (residence_extra_h - 8) * 0.30
    recovery = base + ff_effect + cn_effect + rt_effect
    return float(np.clip(recovery, 0.0, 95.0))






def compute_business_case(recovered_au_kg, recovered_ag_kg, total_tonnage,
                           gold_price, silver_price, capex, opex_per_ton,
                           discount_rate_pct, project_years):
    revenue = recovered_au_kg * 1000 * gold_price + recovered_ag_kg * 1000 * silver_price
    opex_total = opex_per_ton * total_tonnage
    net_cash_flow = revenue - opex_total
    annual_cf = net_cash_flow / project_years if project_years > 0 else net_cash_flow
    roi_pct = (net_cash_flow / capex) * 100 if capex > 0 else float("inf")
    r = discount_rate_pct / 100
    npv = -capex + sum(annual_cf / ((1 + r) ** t) for t in range(1, int(project_years) + 1))
    payback_years = capex / annual_cf if annual_cf > 0 else float("inf")
    return dict(revenue=revenue, opex_total=opex_total, net_cash_flow=net_cash_flow,
                roi_pct=roi_pct, npv=npv, payback_years=payback_years, annual_cf=annual_cf)


def rupiah(x):
    if abs(x) >= 1e12:
        return f"Rp{x/1e12:,.2f} T"
    if abs(x) >= 1e9:
        return f"Rp{x/1e9:,.2f} M"
    if abs(x) >= 1e6:
        return f"Rp{x/1e6:,.1f} jt"
    return f"Rp{x:,.0f}"


# ---------------------------------------------------------------------------
# Session state defaults (skenario acuan proposal)
# ---------------------------------------------------------------------------
if "recovery_pct" not in st.session_state:
    st.session_state.recovery_pct = compute_recovery_pct("Roasting (oksidasi)", 75.0, 0.5, 8.0)
    st.session_state.recovered_au_kg = TOTAL_AU_KG * st.session_state.recovery_pct / 100
    st.session_state.recovered_ag_kg = TOTAL_AG_KG * st.session_state.recovery_pct / 100
if "backfill_pct" not in st.session_state:
    st.session_state.backfill_pct = 25.0
    st.session_state.ton_backfill = TOTAL_TONNAGE * 25.0 / 100

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown(
    '<div class="eyebrow">⛏ ANTAM Hackathon 2026 · Young Mining Innovators</div>'
    f'<h1 style="font-family:{FONT_SANS};font-weight:700;color:{PAPER};'
    'margin-top:0;margin-bottom:3px;">SmartTailing-Au</h1>'
    f'<div style="color:{PAPER_DIM};font-size:0.92rem;margin-bottom:20px;">'
    'Reprocessing tailing Tambang Emas Pongkor (PT ANTAM) — Tim Assalamualaikum ANTAM, ITSB</div>',
    unsafe_allow_html=True,
)

c1, c2, c3 = st.columns(3)
with c1:
    st.markdown(readout("Total Tonase Tailing", f"{TOTAL_TONNAGE:,.0f} ton", "silver"), unsafe_allow_html=True)
with c2:
    st.markdown(readout("Total Au Terkandung", f"{TOTAL_AU_KG:,.1f} kg", "gold"), unsafe_allow_html=True)
with c3:
    st.markdown(readout("Total Ag Terkandung", f"{TOTAL_AG_KG:,.1f} kg", "silver"), unsafe_allow_html=True)

st.write("")
tab_gis, tab_recovery, tab_biz = st.tabs(
    ["🗺️ GIS Dashboard", "⚗️ Recovery Simulation", "💰 Business Case Calculator"]
)

# ---------------------------------------------------------------------------
# TAB 1 — GIS Dashboard
# ---------------------------------------------------------------------------
with tab_gis:
    st.write("")
    section_header(
        "Modul 1", "Peta Dam Cikaret & Panel Peringatan Dini",
        "<b>[Koreksi]</b> TSF Pongkor adalah SATU fasilitas — \"Dam Utama Cikaret\" (Winarno dkk. 2019) "
        "— bukan beberapa zona tersebar di seluruh area konsesi seperti versi sebelumnya. Titik pusat "
        "di bawah masih perkiraan dari pusat area konsesi (data publik); 12 titik & bacaan sensor "
        "tetap <b>sintetis</b> untuk demo, sekarang direpresentasikan sebagai titik pemantauan DALAM "
        "satu fasilitas (radius ~450m), bukan zona/fasilitas terpisah — menunggu koordinat presisi "
        "Cikaret dan data pemantauan riil dari ANTAM."
    )

    map_col, panel_col = st.columns([2, 1])

    with map_col:
        center_lat, center_lon = df.latitude.mean(), df.longitude.mean()
        m = folium.Map(location=[center_lat, center_lon], zoom_start=16, tiles="CartoDB dark_matter")
        for _, row in df.iterrows():
            folium.CircleMarker(
                location=[row.latitude, row.longitude],
                radius=9,
                color=RISK_COLOR[row.risk_category],
                fill=True,
                fill_color=RISK_COLOR[row.risk_category],
                fill_opacity=0.9,
                weight=1.5,
                popup=folium.Popup(
                    f"<b>{row.zone_id}</b> ({row.era.replace('_', ' ')})<br>"
                    f"Tonase: {row.tonnage_ton:,.0f} ton<br>"
                    f"Kadar: {row.grade_au_gpt:.3f} gpt Au / {row.grade_ag_gpt:.2f} gpt Ag<br>"
                    f"Freeboard: {row.freeboard_m} m | Hujan 24j: {row.rainfall_24h_mm} mm | "
                    f"Pergerakan lereng: {row.slope_movement_mm} mm<br>"
                    f"<b>Risiko: {row.risk_category}</b>",
                    max_width=260,
                ),
            ).add_to(m)
        st_folium(m, height=460, width=None, returned_objects=[])
        st.markdown(
            f'<div style="font-size:0.78rem;color:{PAPER_DIM};margin-top:4px;">'
            f'<span style="color:{MOSS};">●</span> Low &nbsp;&nbsp; '
            f'<span style="color:{AMBER};">●</span> Medium &nbsp;&nbsp; '
            f'<span style="color:{FAULT};">●</span> High</div>',
            unsafe_allow_html=True,
        )

    with panel_col:
        st.markdown('<div class="eyebrow">Panel Peringatan Dini</div>', unsafe_allow_html=True)
        alert_df = df[df.risk_category != "Low"].sort_values(
            "risk_category", key=lambda s: s.map({"High": 0, "Medium": 1})
        )
        if alert_df.empty:
            st.markdown(readout("Status", "Aman", "moss", "Tidak ada zona Medium/High saat ini"),
                        unsafe_allow_html=True)
        else:
            for _, row in alert_df.iterrows():
                triggers = []
                if row.freeboard_m < 1.5:
                    triggers.append(f"freeboard {row.freeboard_m} m")
                if row.rainfall_24h_mm > 50:
                    triggers.append(f"hujan 24j {row.rainfall_24h_mm} mm")
                if row.slope_movement_mm > 3:
                    triggers.append(f"pergerakan lereng {row.slope_movement_mm} mm")
                color = FAULT if row.risk_category == "High" else AMBER
                st.markdown(
                    f'<div class="alert-card" style="border-left:3px solid {color};">'
                    f'<div class="alert-title">{row.zone_id} '
                    f'<span style="color:{color};font-size:0.7rem;">● {row.risk_category.upper()}</span></div>'
                    f'<div class="alert-trigger">Pemicu: {"; ".join(triggers)}</div></div>',
                    unsafe_allow_html=True,
                )

        st.write("")
        st.markdown('<div class="eyebrow">Ringkasan Risiko</div>', unsafe_allow_html=True)
        counts = df.risk_category.value_counts()
        rc1, rc2, rc3 = st.columns(3)
        for col, cat, accent in zip([rc1, rc2, rc3], ["Low", "Medium", "High"], ["moss", "amber", "fault"]):
            with col:
                st.markdown(readout(cat, str(int(counts.get(cat, 0))), accent), unsafe_allow_html=True)

    with st.expander("Lihat tabel lengkap 12 titik pemantauan"):
        st.dataframe(df, hide_index=True, use_container_width=True)

    st.write("")
    st.markdown('<div class="eyebrow">Masalah Kapasitas TSF — Solusi</div>', unsafe_allow_html=True)
    st.caption(
        "Ini masukan utama mentor di sprint: masalah ANTAM bukan cuma nilai ekonomi tailing yang "
        "belum termanfaatkan, tapi kapasitas TSF yang makin terbatas. Bagian ini jawabannya."
    )

    st.markdown(f"""
**Koreksi jujur dulu:** reprocessing untuk ambil Au/Ag **TIDAK signifikan mengurangi volume
tailing** — logam yang diambil (±76 ton dari 3,22 juta ton material) cuma ±0,002% dari total
massa. Hampir semua massa yang diproses tetap jadi residu. Kalau dipresentasikan seolah
reprocessing = tailing berkurang drastis, itu klaim yang gampang dipatahkan juri teknis.

**Temuan kunci (baru, hasil penelusuran lebih lanjut):** ANTAM Pongkor **sudah mengoperasikan
Total Tailing Backfill System** — tailing yang sudah didetoksifikasi (sianida diturunkan ke
bawah 0,5 ppm) dicampur semen dan dipompa kembali ke void bawah tanah bekas tambang (metode
cut-and-fill). Ini bukan wacana, sudah berjalan sejak lama, dan dilaporkan konsisten di sumber
2018 maupun 2026. Bahkan backfill ini **wajib secara struktural** untuk metode cut-and-fill —
menopang dinding & lantai kerja sebelum level di atasnya bisa ditambang.

**[Update] Ketemu angka split operasional yang lebih konkret** (Mongabay 2016, mengutip
manajemen ANTAM): tailing HASIL PENGOLAHAN SAAT INI dibagi **60% ke lubang tambang (backfill)
dan 40% ke Dam Cikaret (permukaan)**. Ini bukan lagi soal "apakah ada backfill", tapi
konfirmasi bahwa backfill sudah jadi jalur MAYORITAS untuk tailing operasional — bukan
sekadar praktik sampingan. Tetap belum menjawab pertanyaan slack capacity untuk tailing LAMA
(baris di bawah), tapi ini konteks kuat bahwa sistemnya sudah matang & terbukti jalan besar.

**Ini mengubah rekomendasi kami:** dibanding mengusulkan dry-stacking (infrastruktur BARU, capex
baru, dan — sudah dijelaskan di atas — butuh studi geoteknik ekstra untuk iklim tropis), jalur
yang jauh lebih murah dan rendah-risiko adalah: **alirkan sebagian residu tailing LAMA (hasil
reprocessing SmartTailing-Au) ke sistem backfill yang SUDAH ADA**, bukan bangun fasilitas baru
dari nol. ANTAM sudah punya paste plant, sistem pemompaan, dan proses pencampuran semen —
tinggal soal kapasitas & penjadwalan, bukan infrastruktur baru.

**Yang jujur belum kami ketahui (pertanyaan tepat untuk mentor):** rasio 60/40 di atas itu untuk
tailing OPERASIONAL saat ini — apakah ada "slack" kapasitas void bawah tanah DI LUAR itu,
khusus untuk tailing LAMA yang sudah menumpuk di Dam Cikaret? Void baru tercipta seiring
penambangan berjalan, tapi kami tidak tahu apakah lajunya lebih cepat dari kebutuhan 60% yang
sudah berjalan (ada slack, bisa nampung tailing lama juga) atau sudah pas terpakai (perlu
penjadwalan khusus, mis. diprioritaskan menjelang akhir tambang saat
produksi ore melambat tapi void masih tersedia).
    """)

    st.markdown('<div class="eyebrow">Pertumbuhan Tailing — Historis & Proyeksi</div>', unsafe_allow_html=True)
    st.caption(
        "Menjawab: seberapa cepat TSF terisi, dan seberapa besar lagi sampai akhir umur tambang? "
        "Garis solid = interpolasi linear dari 2 titik acuan proposal (2011 & 2026, keduanya riil/"
        "terverifikasi) — BUKAN data tahunan asli, karena kami tidak punya tonase tahunan granular. "
        "Garis putus-putus = proyeksi dengan laju yang sama ke depan."
    )

    RATE_PER_YEAR = (TOTAL_TONNAGE - 1_460_000) / (2026 - 2011)  # ton/tahun, dari 2 titik acuan proposal
    years_hist = list(range(2011, 2027))
    cum_hist = [1_460_000 + RATE_PER_YEAR * (y - 2011) for y in years_hist]
    years_fc = list(range(2026, 2032))
    cum_fc = [TOTAL_TONNAGE + RATE_PER_YEAR * (y - 2026) for y in years_fc]

    fig_tsf = go.Figure()
    fig_tsf.add_trace(go.Scatter(
        x=years_hist, y=cum_hist, mode="lines+markers", name="Historis (interpolasi)",
        line=dict(color=ORE_GOLD, width=3), marker=dict(size=6),
    ))
    fig_tsf.add_trace(go.Scatter(
        x=years_fc, y=cum_fc, mode="lines+markers", name="Proyeksi",
        line=dict(color=ORE_GOLD, width=3, dash="dot"), marker=dict(size=6, symbol="circle-open"),
    ))
    # Marker acuan nyata
    fig_tsf.add_trace(go.Scatter(
        x=[2011, 2026], y=[1_460_000, TOTAL_TONNAGE], mode="markers", name="Titik acuan riil",
        marker=dict(size=11, color=SLATE_SILVER, line=dict(width=2, color=PAPER)), showlegend=False,
    ))
    # Rentang ketidakpastian umur tambang 2030 (MIND ID) vs 2031+ (GM Pongkor, Okt 2025)
    fig_tsf.add_vrect(x0=2030, x1=2031, fillcolor=FAULT, opacity=0.12, line_width=0)
    fig_tsf.add_annotation(x=2030.5, y=max(cum_fc)*1.04, text="akhir IUP: 2030–2031+",
                            showarrow=False, font=dict(family=FONT_MONO, size=10, color=FAULT))
    fig_tsf.update_layout(
        xaxis=dict(showgrid=False, tickfont=dict(family=FONT_SANS, size=11), dtick=2),
        yaxis=dict(gridcolor=CORE, tickformat=",.0f", ticksuffix=" ton"),
        legend=dict(orientation="h", y=-0.18, font=dict(family=FONT_SANS, size=11)),
    )
    st.plotly_chart(chart_layout(fig_tsf, "Kumulatif Tailing Tersimpan (ton)", height=340),
                    use_container_width=True)
    st.markdown(
        f"Proyeksi total sampai **2030**: **{cum_fc[2030-2026]:,.0f} ton** · sampai **2031**: "
        f"**{cum_fc[2031-2026]:,.0f} ton** *(dengan asumsi laju konstan {RATE_PER_YEAR:,.0f} ton/tahun — "
        f"lihat catatan di bawah soal kenapa laju riil kemungkinan TIDAK konstan)*"
    )
    with st.expander("Kenapa garis ini linear, dan apa yang sebenarnya kami tahu soal produksi tahunan"):
        st.markdown(f"""
Kami TIDAK punya data tonase tailing tahunan granular Pongkor — cuma 2 titik acuan (2011 riil,
2026 estimasi) dari proposal. Interpolasi linear di atas itu asumsi paling sederhana yang bisa
dipertanggungjawabkan dari 2 titik itu, BUKAN klaim bahwa laju penambangan benar-benar konstan
setiap tahun.

**Data riil yang kami temukan (produksi EMAS tahunan, bukan tonase tailing — beda satuan, tapi
konteks yang relevan):** produksi emas ANTAM (gabungan Pongkor + Cibaliung) menurun dari 2.562 kg
(2013) ke 1.957 kg (2018), lalu relatif stabil di kisaran 1.670–1.960 kg (2019-2021). GM Pongkor
sendiri (Oktober 2025) menyebut produksi Pongkor saat ini "sekitar 1 ton/tahun." Pola menurun-lalu-
stabil ini konsisten dengan tren kadar bijih menurun yang disebut proposal — TAPI karena tonase
bijih diproses bisa naik walau kg emas turun (kalau kadar makin rendah, butuh lebih banyak ton
bijih untuk hasil emas yang sama), kami TIDAK bisa langsung mengonversi angka produksi emas ini
jadi tonase tailing tahunan tanpa asumsi tambahan yang tidak bisa kami verifikasi. Itu kenapa
grafik di atas tetap pakai interpolasi linear sederhana, bukan kurva yang mengikuti pola produksi
emas ini secara langsung — lebih jujur mengaku sederhana daripada pura-pura presisi.

**Sumber:** Databoks/Katadata (produksi emas 2013-2021); PERHAPI, wawancara GM Pongkor Nilus
Rahmat (Oktober 2025, MediaMIND) — juga sumber kutipan "lebih dari 2031" untuk umur tambang.
        """)

    st.markdown('<div class="eyebrow">Eksplorasi Skenario — ilustratif</div>', unsafe_allow_html=True)
    backfill_pct = st.slider(
        "Asumsi % residu tailing lama yang bisa dialirkan ke backfill bawah tanah existing (%)",
        0, 100, 25,
        help="Kapasitas riil BELUM diketahui — ini murni eksplorasi 'bagaimana kalau'. Default 25% "
             "sengaja konservatif mengingat backfill saat ini kemungkinan sudah banyak terpakai untuk "
             "tailing operasional. Geser untuk lihat dampaknya kalau asumsinya beda."
    )
    ton_backfill = TOTAL_TONNAGE * backfill_pct / 100
    ton_permukaan = TOTAL_TONNAGE - ton_backfill
    st.session_state.backfill_pct = backfill_pct
    st.session_state.ton_backfill = ton_backfill
    bc1, bc2 = st.columns(2)
    with bc1:
        st.markdown(readout("Ke Backfill Bawah Tanah", f"{ton_backfill:,.0f} ton", "moss",
                             "Tidak butuh penyimpanan permukaan sama sekali"), unsafe_allow_html=True)
    with bc2:
        st.markdown(readout("Masih Butuh Permukaan", f"{ton_permukaan:,.0f} ton", "amber",
                             "Kandidat untuk dry-stacking (dgn studi geoteknik) — lihat catatan tropis di atas"),
                    unsafe_allow_html=True)
    st.caption(
        "Kombinasi realistis: backfill bawah tanah untuk porsi yang muat (memakai infrastruktur "
        "existing, risiko & capex rendah), dry-stacking untuk sisanya (infrastruktur baru, perlu "
        "studi geoteknik tropis). Dua-duanya lebih baik dari status quo (semua kembali ke TSF basah)."
    )

    st.markdown('<div class="eyebrow">Manfaat Tambahan</div>', unsafe_allow_html=True)
    st.caption(
        "Filtered tailings (baik untuk backfill maupun dry-stack) juga dilaporkan memperbaiki "
        "recovery logam & sianida sisa dari cairan yang tersaring — potensi manfaat ganda di luar "
        "pengurangan volume, belum dihitung di prototipe ini."
    )

    with st.expander("Kalimat siap pakai & sumber"):
        st.markdown(f"""
**Kalimat siap pakai:** *"Reprocessing untuk nilai ekonomi dan pengurangan volume TSF itu dua
masalah berbeda — reprocessing sendiri tidak banyak mengurangi volume. Tapi ANTAM sudah punya
Total Tailing Backfill System yang beroperasi — kami usulkan mengalirkan sebagian residu tailing
LAMA ke situ, memakai infrastruktur yang sudah ada, bukan membangun fasilitas baru. Sisanya, kalau
ada, jadi kandidat dry-stacking dengan studi geoteknik khusus untuk iklim tropis."*

**Sumber:** ZonaSultra (2018) & KabarTambang (2026) — Total Tailing Backfill System Pongkor;
IAGI/jurnal geoteknik ITB — metode cut-and-fill Pongkor; McKenna/ACG Paste conference,
Hatch — dry-stacking di iklim tropis (New Caledonia, Brasil).
        """)

# ---------------------------------------------------------------------------
# TAB 2 — Recovery Simulation
# ---------------------------------------------------------------------------
with tab_recovery:
    st.write("")
    section_header(
        "Modul 2", "Simulasi Recovery",
        "Emas Pongkor berbentuk elektrum halus (3-24 mikron) terkunci dalam pirit — preg-robber, "
        "perlu pretreatment (roasting/bioleaching) sebelum sianidasi."
    )

    st.markdown('<div class="eyebrow">Tahap 0 — Profil Diagnostic Leaching</div>', unsafe_allow_html=True)
    st.caption(
        "Sebelum pilih metode: ini asumsi DI MANA emas/perak Pongkor terikat, disederhanakan jadi 4 "
        "kategori dari prosedur diagnostic leaching 5-tahap (expander referensi di bawah — dan itu "
        "cukup untuk demo interaktif, TAPI bukan pengganti uji lab yang sesungguhnya butuh assay "
        "bertahap, bukan cuma slider). Kategori mana yang dominan menentukan metode ekstraksi mana yang PAS."
    )

    dlc1, dlc2, dlc3 = st.columns(3)
    with dlc1:
        dl_bebas = st.slider(DL_LABELS["bebas"], 0, 35, int(DL_DEFAULTS["bebas"]),
                              help="Emas yang sudah lepas/gampang larut sianida langsung, di kondisi apa pun.")
    with dlc2:
        dl_sedang = st.slider(DL_LABELS["sulfida_sedang"], 0, 35, int(DL_DEFAULTS["sulfida_sedang"]),
                               help="Terasosiasi sulfida yang relatif mudah dibongkar (mis. pirotit).")
    with dlc3:
        dl_silikat = st.slider(DL_LABELS["silikat"], 0, 25, int(DL_DEFAULTS["silikat"]),
                                help="Terkunci silikat — roasting/bioleaching TIDAK banyak membantu di kategori ini (keduanya menyasar sulfida, bukan silikat).")

    dl_profile = {"bebas": float(dl_bebas), "sulfida_sedang": float(dl_sedang), "silikat": float(dl_silikat)}
    dl_resisten = 100.0 - sum(dl_profile.values())

    fig_dl = go.Figure()
    for cat, color in [("bebas", MOSS), ("sulfida_sedang", AMBER), ("sulfida_resisten", FAULT), ("silikat", SLATE_SILVER)]:
        val = dl_resisten if cat == "sulfida_resisten" else dl_profile[cat]
        fig_dl.add_trace(go.Bar(
            y=["Profil"], x=[val], orientation="h", marker_color=color, name=DL_LABELS[cat],
            text=[f"{val:.0f}%"] if val >= 4 else [""], textposition="inside",
            textfont=dict(family=FONT_MONO, color=PAPER, size=12),
        ))
    fig_dl.update_layout(
        barmode="stack", height=60, plot_bgcolor=STONE, paper_bgcolor=STONE,
        margin=dict(t=4, b=4, l=4, r=4), showlegend=False,
        xaxis=dict(visible=False, range=[0, 100]), yaxis=dict(visible=False),
    )
    st.plotly_chart(fig_dl, use_container_width=True)
    st.markdown(
        f'<div style="display:flex;gap:18px;flex-wrap:wrap;font-size:0.78rem;color:{PAPER_DIM};margin-top:-8px;margin-bottom:10px;">'
        f'<span><span style="color:{MOSS};">●</span> Bebas {dl_profile["bebas"]:.0f}%</span>'
        f'<span><span style="color:{AMBER};">●</span> Sulfida labil {dl_profile["sulfida_sedang"]:.0f}%</span>'
        f'<span><span style="color:{FAULT};">●</span> Sulfida resisten {dl_resisten:.0f}%</span>'
        f'<span><span style="color:{SLATE_SILVER};">●</span> Silikat {dl_profile["silikat"]:.0f}%</span>'
        f'</div>', unsafe_allow_html=True,
    )

    if dl_resisten >= 60:
        st.error(
            f"🔴 **{dl_resisten:.0f}% terkunci sulfida resisten — kasus ekstrem, pretreatment oksidatif "
            f"wajib.** Dari 2 metode yang dimodelkan di sini, Roasting unggul dari Bioleaching untuk "
            f"fraksi ini. **Catatan jujur:** untuk kasus se-ekstrem ini, literatur industri sering "
            f"menyebut *Pressure Oxidation (POX)* sebagai opsi teknis terbaik — beberapa sumber melaporkan "
            f"recovery ~10pp lebih tinggi dari roasting — tapi capex-nya juga lebih besar, dan POX belum "
            f"dimodelkan di prototipe ini (lihat expander referensi)."
        )
    elif dl_resisten >= 20:
        st.warning(
            f"🟠 **{dl_resisten:.0f}% terkunci sulfida resisten → pretreatment direkomendasikan** "
            f"untuk memaksimalkan recovery, meski dampaknya tidak se-drastis profil lebih refraktori."
        )
    else:
        st.success(
            f"🟢 **Cuma {dl_resisten:.0f}% terkunci → sianidasi langsung relatif memadai**, "
            f"pretreatment jadi opsional, bukan keharusan."
        )
    if dl_profile["silikat"] >= 15:
        st.caption(
            f"ℹ️ {dl_profile['silikat']:.0f}% terkunci silikat itu TIDAK banyak terbantu roasting/bioleaching "
            f"— keduanya menyasar sulfida. Kalau fraksi ini besar, mungkin perlu pendekatan lain di luar 2 "
            f"metode yang tersedia di sini."
        )

    st.write("")
    left, right = st.columns([1, 1.3])
    with left:
        st.markdown('<div class="eyebrow">Tahap 1 — Pretreatment</div>', unsafe_allow_html=True)
        method = st.selectbox("Metode pretreatment", list(METHOD_KEYS.keys()), index=1,
                               label_visibility="collapsed")
        st.caption(
            f"Pada profil di atas ({dl_resisten:.0f}% terkunci resisten): baseline "
            f"{compute_base_recovery_pct('baseline', dl_profile):.1f}% / Roasting "
            f"{compute_base_recovery_pct('roasting', dl_profile):.1f}% / Bioleaching "
            f"{compute_base_recovery_pct('bioleaching', dl_profile):.1f}%."
        )

        st.write("")
        st.markdown('<div class="eyebrow">Tahap 2 — Sianidasi (independen dari metode di atas)</div>',
                    unsafe_allow_html=True)
        fine_fraction = st.slider("Fraksi halus diproses (%)", 50, 95, 75)
        cyanide_dose = st.slider("Dosis sianida (kg/ton)", 0.3, 3.0, 0.5, step=0.05,
                                  help="Titik acuan 0,5 kg/ton dipertahankan sama persis dengan proposal "
                                       "(supaya baseline 85% Roasting tetap cocok). Literatur pasca-roasting "
                                       "menunjukkan 0,8–2 kg/ton lebih umum (lihat expander referensi di bawah) "
                                       "— 0,5 ada di sisi optimis, wajar diuji-sensitivitas.")
        residence_time = st.slider("Tambahan waktu tinggal (jam)", 0, 16, 8)
        st.caption(
            "3 parameter ini mengatur tahap sianidasi SETELAH pretreatment — bukan bagian dari "
            "metode pretreatment itu sendiri, jadi nilainya sengaja tidak ikut berubah kalau metode "
            "di atas diganti. Yang berubah kalau metode diganti: baseline recovery-nya. Yang berubah "
            "kalau slider ini digeser: penyesuaian di sekitar baseline itu — arah naik/turunnya sesuai "
            "prinsip leaching umum (lebih halus/dosis lebih tinggi/waktu lebih lama → recovery naik), "
            "tapi KEMIRINGAN garisnya ilustratif, belum dikalibrasi ke testwork sampel Pongkor spesifik."
        )

        recovery_pct = compute_recovery_pct(method, fine_fraction, cyanide_dose, residence_time,
                                             dl_profile=dl_profile)
        recovered_au = TOTAL_AU_KG * recovery_pct / 100
        recovered_ag = TOTAL_AG_KG * recovery_pct / 100

        st.session_state.recovery_pct = recovery_pct
        st.session_state.recovered_au_kg = recovered_au
        st.session_state.recovered_ag_kg = recovered_ag

        baseline_pct = compute_recovery_pct("Tanpa pretreatment (baseline)", 75, 0.5, 8,
                                             dl_profile=dl_profile)
        st.write("")
        st.markdown(readout("Recovery Skenario Ini", f"{recovery_pct:.1f}%", "gold",
                             f"{recovery_pct - baseline_pct:+.1f} pp vs baseline tanpa pretreatment, "
                             f"profil sama"),
                    unsafe_allow_html=True)

    with right:
        m1, m2 = st.columns(2)
        with m1:
            st.markdown(readout("Au Terecover", f"{recovered_au:,.1f} kg", "gold",
                                 f"dari {TOTAL_AU_KG:,.1f} kg terkandung"), unsafe_allow_html=True)
        with m2:
            st.markdown(readout("Ag Terecover", f"{recovered_ag:,.1f} kg", "silver",
                                 f"dari {TOTAL_AG_KG:,.1f} kg terkandung"), unsafe_allow_html=True)

        st.write("")
        method_color = {"baseline": LINE, "roasting": ORE_GOLD, "bioleaching": MOSS}[METHOD_KEYS[method]]
        fig_rec = go.Figure(go.Indicator(
            mode="gauge+number",
            value=recovery_pct,
            number={"suffix": "%", "font": {"family": FONT_MONO, "size": 46, "color": PAPER}},
            title={"text": method.upper(), "font": {"family": FONT_MONO, "size": 13, "color": PAPER_DIM}},
            gauge={
                "axis": {"range": [0, 100], "tickcolor": PAPER_DIM,
                         "tickfont": {"family": FONT_MONO, "size": 10, "color": PAPER_DIM}},
                "bar": {"color": method_color, "thickness": 0.75},
                "bgcolor": CORE, "borderwidth": 1, "bordercolor": LINE,
                "steps": [
                    {"range": [0, 50], "color": "rgba(181,67,58,0.18)"},
                    {"range": [50, 80], "color": "rgba(219,127,23,0.18)"},
                    {"range": [80, 100], "color": "rgba(107,142,90,0.18)"},
                ],
            },
        ))
        fig_rec.update_layout(
            paper_bgcolor=STONE, font=dict(family=FONT_SANS, color=PAPER),
            height=260, margin=dict(t=55, b=15, l=35, r=35),
        )
        st.plotly_chart(fig_rec, use_container_width=True)
        st.caption(
            "Cuma skenario yang sedang Anda pakai — perbandingan ke baseline/metode lain "
            "sudah ada di angka \"± pp vs baseline\" di kartu sebelah kiri. Zona merah/kuning/hijau "
            "di gauge menandai <50% / 50-80% / >80% sebagai konteks kasar, bukan ambang resmi."
        )

    st.info(
        "**[Perlu diverifikasi di sprint]** Koefisien sensitivitas fraksi halus/dosis sianida/"
        "waktu tinggal di luar titik acuan bersifat ilustratif. Skenario acuan (fraksi halus 75%, "
        "sianida 0,5 kg/ton, +8 jam) dikalibrasi persis ke angka proposal — 85% (Roasting) / "
        "80% (Bioleaching) / 30% (baseline) — tapi belum diuji khusus untuk sampel Pongkor."
    )

    with st.expander("🔬 Metodologi di balik Tahap 0 di atas: Diagnostic Leaching"):
        st.markdown(f"""
Slider "fraksi mudah diakses" di Tahap 0 bukan angka bebas — itu representasi dari hasil
**diagnostic leaching**, prosedur baku industri untuk memastikan DI MINERAL APA emas
Pongkor benar-benar terkunci, bukan cuma mengandalkan karakterisasi dari studi 2011. Model
recovery di app ini secara matematis memakai profil ini (lihat `compute_base_recovery_pct`
di kode) — bukan sekadar ilustrasi, tapi benar-benar menentukan hasil akhir.

**Prosedur standar 5-tahap** (mengacu praktik SRK Consulting & literatur metalurgi):

| Tahap | Reagen | Mengungkap |
|---|---|---|
| 1 | Gravity concentration + sianidasi | Emas bebas/gampang larut (bukan refraktori) |
| 2 | HCl | Emas terasosiasi sulfida labil (mis. pirotit) |
| 3 | H₂SO₄ / oksidator sedang | Emas terasosiasi sulfida lebih resisten |
| 4 | Oksidator kuat (mis. HNO₃) | Emas terkunci pirit/arsenopirit (kasus yang diklaim Pongkor) |
| 5 | HF | Emas terkunci silikat |

Tiap tahap: residu dari tahap sebelumnya di-assay, gold yang "terbuka" di tahap itu dihitung.
Hasilnya berupa breakdown kuantitatif — misal "60% emas ada di sulfida pirit, 25% di
silikat, 15% bebas" — bukan cuma label kualitatif "refraktori".

**Kenapa ini relevan untuk SmartTailing-Au:** klaim "elektrum 3-24 mikron terkunci pirit"
di proposal itu diwarisi dari sitasi 2011 — belum pernah dikonfirmasi ulang pada tailing
saat ini. Ada studi kasus nyata (ore kompleks Au/Ag, Turki — ScienceDirect 2009) dengan
pola serupa: sianidasi langsung cuma dapat 47-49% recovery, lalu diagnostic leaching
membuktikan penyebabnya emas terenkapsulasi halus di sulfida — pola diagnosis yang sama
persis yang direkomendasikan di sini untuk sampel Pongkor.

**Kalimat siap pakai:** *"Sebelum tim mengoptimasi parameter proses, kami merekomendasikan
diagnostic leaching 5-tahap untuk mengonfirmasi ulang deportment emas pada sampel tailing
saat ini — supaya asumsi 'terkunci pirit' yang mendasari seluruh model recovery ini
terverifikasi, bukan diwariskan dari studi 15 tahun lalu."*
        """)


with tab_biz:
    st.write("")
    section_header(
        "Modul 3", "Business Case Calculator",
        f"Pakai hasil recovery dari Modul 2: {st.session_state.recovery_pct:.1f}% → "
        f"{st.session_state.recovered_au_kg:,.1f} kg Au & {st.session_state.recovered_ag_kg:,.1f} kg Ag."
    )

    p1, p2, p3 = st.columns(3)
    with p1:
        st.markdown('<div class="eyebrow">Harga Komoditas</div>', unsafe_allow_html=True)
        gold_price = st.number_input("Harga emas (Rp/gram)", value=2_690_000, step=10_000, min_value=1,
                                      help="Default = harga Antam 8 Agu 2026. WAJIB dicek ulang sebelum presentasi (harga berubah harian).")
        silver_price = st.number_input("Harga perak (Rp/gram)", value=38_900, step=100, min_value=1,
                                        help="Default = angka 14 Jul 2026 dari proposal, BELUM diverifikasi ulang. Cek harga terbaru sebelum dipakai final.")
    with p2:
        st.markdown('<div class="eyebrow">Capex & Opex</div>', unsafe_allow_html=True)
        capex = st.number_input("Capex (Rp)", value=50_000_000_000, step=1_000_000_000, format="%d", min_value=1,
                                 help="Placeholder dari proposal. Sanity check kasar dari analogi skala industri "
                                      "(lihat expander referensi) menunjukkan angka realistis kemungkinan jauh "
                                      "lebih tinggi — tapi ini BUKAN pengganti quote vendor riil, cuma order-of-magnitude check.")
        opex_per_ton = st.number_input("Opex (Rp/ton diproses)", value=150_000, step=10_000, min_value=0,
                                        help="Nilai ini dipertahankan sama dengan proposal supaya konsisten dengan "
                                             "dokumen yang sudah disubmit. Benchmark literatur (lihat expander di "
                                             "bawah) menunjukkan angka ini kemungkinan UNDERESTIMATE, bukan overestimate.")
    with p3:
        st.markdown('<div class="eyebrow">Asumsi Proyek</div>', unsafe_allow_html=True)
        discount_rate = st.number_input("Discount rate (%/tahun)", value=10.0, step=0.5, min_value=0.0,
                                         help="10% konsisten dengan konvensi studi kelayakan tambang (umumnya 8-12%, "
                                              "rata-rata proyek riil 7,18%) — lihat expander referensi.")
        project_years = st.number_input("Umur proyek reprocessing (tahun)", value=5, step=1, min_value=1,
                                         help="Ilustratif — terkait ketidakpastian umur tambang 2030 vs 2031+.")



    with st.expander("📚 Dasar asumsi & referensi"):
        st.caption(
            "Diringkas dari studi literatur (Agustus 2026) — bukan data spesifik Pongkor, tetap perlu "
            "divalidasi mentor/vendor ANTAM. Kurs acuan: Rp17.800/USD (kurs tengah BI, 11 Agu 2026)."
        )
        st.markdown("""
| Parameter | Nilai dipakai | Benchmark literatur | Sumber |
|---|---|---|---|
| Dosis sianida pasca-roasting | 0,5 kg/ton | 0,8–2 kg/ton (tanpa pretreatment: 16-20 kg/ton) | ScienceDirect; paten USPTO |
| Opex | Rp150.000/ton (≈USD 8,4) | USD 10-30/ton umum; +USD 10-20/ton khusus roasting | Paten USPTO roasting; 911Metallurgist |
| Discount rate | 10% | 8-12% umum (rata-rata 100 proyek riil: 7,18%) | Mining Doc; MassMin2020; Selborne Research |
| Capex | Rp50 M (placeholder) | Order-of-magnitude: USD 1-10 juta+ tergantung skala | Zenith Crusher; Foshan ORO *(analogi kasar, BUKAN quote EPC/vendor)* |
| *Metode terbaik kasus ekstrem* | *Roasting (dimodelkan)* | *POX dilaporkan ~10pp lebih tinggi dari roasting di kasus refraktori berat — TIDAK dimodelkan di app ini* | Wikipedia; Prominer; ZJH Minerals |
| *Biaya backfill (opsional, di bawah)* | *Rp200rb/ton (asumsi kasar)* | *Binder/semen s.d. 70% biaya backfill; backfill 10-30% opex tambang total; capex paste plant besar USD 30-50 juta* | Engineer Live; AMIX Systems; Sika/Geomechanics.io |
        """)
        st.caption(
            "⚠️ Dosis sianida, opex, & capex SEMUA ada di BAWAH benchmark literaturnya — pola yang "
            "konsisten (bukan kebetulan): asumsi proposal cenderung ke sisi optimis/hemat, bukan "
            "berlebihan. Discount rate 10% ada DI DALAM rentang wajarnya, tidak dianggap bias ke arah manapun. "
            "Biaya backfill (baris terakhir) TIDAK punya sitasi 'Rp/ton' langsung — diturunkan kasar dari "
            "rasio biaya, bukan angka yang dikutip langsung, jadi paling tidak pasti dari semua parameter di "
            "atas. Yang TIDAK bisa ditemukan dasarnya sama sekali: kemiringan (bukan arah) sensitivitas "
            "fraksi halus/dosis sianida/waktu tinggal — butuh testwork sampel Pongkor spesifik."
        )

    st.markdown('<div class="eyebrow">Integrasi Backfill Bawah Tanah (opsional — fitur baru)</div>',
                unsafe_allow_html=True)
    include_backfill = st.checkbox(
        "Sertakan biaya backfill bawah tanah dalam perhitungan",
        value=False,
        help="Kalau TIDAK dicentang, angka di bawah persis konsisten dengan proposal yang sudah "
             "disubmit. Kalau dicentang, ini fitur BARU (hasil integrasi solusi TSF Modul 1) yang "
             "menambah biaya backfill sebagai opex tambahan untuk porsi tailing yang dialirkan "
             "ke backfill — TIDAK ada di proposal asli."
    )
    backfill_cost_total = 0.0
    if include_backfill:
        bfc1, bfc2 = st.columns(2)
        with bfc1:
            st.markdown(readout("Ton ke Backfill", f"{st.session_state.ton_backfill:,.0f} ton", "moss",
                                 f"Dari slider {st.session_state.backfill_pct:.0f}% di Modul 1"),
                        unsafe_allow_html=True)
        with bfc2:
            backfill_cost_per_ton = st.number_input(
                "Asumsi biaya backfill (Rp/ton)", value=200_000, step=10_000, min_value=0,
                help="Estimasi KASAR — didominasi biaya semen/binder. TIDAK ada sitasi 'Rp/ton' "
                     "langsung, ini diturunkan dari rasio biaya (lihat expander referensi di atas). "
                     "Paling perlu diganti dengan angka riil dari mentor/tim procurement ANTAM "
                     "dibanding parameter lain di modul ini."
            )
        backfill_cost_total = st.session_state.ton_backfill * backfill_cost_per_ton
        st.caption(
            f"+ {rupiah(backfill_cost_total)} ditambahkan ke opex total di bawah. Catatan: capex paste "
            f"plant TIDAK ditambahkan di sini — ANTAM sudah mengoperasikan sistem ini, jadi diasumsikan "
            f"capex baru minimal KECUALI ternyata butuh ekspansi kapasitas (pertanyaan terbuka untuk mentor)."
        )

    res = compute_business_case(
        st.session_state.recovered_au_kg, st.session_state.recovered_ag_kg, TOTAL_TONNAGE,
        gold_price, silver_price, capex, opex_per_ton, discount_rate, project_years,
    )
    if include_backfill:
        res["opex_total"] += backfill_cost_total
        res["net_cash_flow"] -= backfill_cost_total
        res["roi_pct"] = (res["net_cash_flow"] / capex) * 100 if capex > 0 else float("inf")
        res["annual_cf"] = res["net_cash_flow"] / project_years if project_years > 0 else res["net_cash_flow"]
        r_rate = discount_rate / 100
        res["npv"] = -capex + sum(res["annual_cf"] / ((1 + r_rate) ** t) for t in range(1, int(project_years) + 1))
        res["payback_years"] = capex / res["annual_cf"] if res["annual_cf"] > 0 else float("inf")

    st.write("")
    r1, r2, r3, r4 = st.columns(4)
    with r1:
        st.markdown(readout("Revenue", rupiah(res["revenue"]), "gold"), unsafe_allow_html=True)
    with r2:
        st.markdown(readout("Opex Total", rupiah(res["opex_total"]), "fault"), unsafe_allow_html=True)
    with r3:
        st.markdown(readout("Net Cash Flow", rupiah(res["net_cash_flow"]), "silver"), unsafe_allow_html=True)
    with r4:
        roi_accent = "amber" if res["roi_pct"] > 1000 else "moss"
        st.markdown(readout("ROI", f"{res['roi_pct']:,.0f}%", roi_accent), unsafe_allow_html=True)

    st.write("")
    r5, r6 = st.columns(2)
    with r5:
        st.markdown(readout("NPV", rupiah(res["npv"]), "gold", f"Discount rate {discount_rate}%, {project_years} tahun"),
                    unsafe_allow_html=True)
    with r6:
        pb = res["payback_years"]
        pb_val = f"{pb:.2f} tahun" if pb != float("inf") else "—"
        pb_sub = "Sangat cepat karena capex masih placeholder — lihat catatan di bawah" if (pb != float("inf") and pb < 1) else None
        st.markdown(readout("Payback Period", pb_val, "silver", pb_sub), unsafe_allow_html=True)

    st.write("")
    st.markdown('<div class="eyebrow">Alur Nilai</div>', unsafe_allow_html=True)
    opex_pct = (res["opex_total"] / res["revenue"] * 100) if res["revenue"] > 0 else 0
    capex_pct = (capex / res["net_cash_flow"] * 100) if res["net_cash_flow"] > 0 else 0
    net_final = res["net_cash_flow"] - capex

    st.markdown(f"""
<table style="width:100%;border-collapse:collapse;font-family:{FONT_MONO};font-size:0.98rem;">
<tr><td style="padding:7px 4px;color:{PAPER_DIM};">Revenue</td>
    <td style="padding:7px 4px;text-align:right;color:{PAPER};font-weight:600;">{rupiah(res['revenue'])}</td></tr>
<tr><td style="padding:7px 4px;color:{FAULT};">− Opex</td>
    <td style="padding:7px 4px;text-align:right;color:{FAULT};">{rupiah(res['opex_total'])} <span style="color:{PAPER_DIM};font-size:0.85rem;">({opex_pct:.1f}%)</span></td></tr>
<tr style="border-top:1px solid {LINE};"><td style="padding:7px 4px;color:{PAPER};">= Net Cash Flow</td>
    <td style="padding:7px 4px;text-align:right;color:{SLATE_SILVER};font-weight:600;">{rupiah(res['net_cash_flow'])}</td></tr>
<tr><td style="padding:7px 4px;color:{FAULT};">− Capex</td>
    <td style="padding:7px 4px;text-align:right;color:{FAULT};">{rupiah(capex)} <span style="color:{PAPER_DIM};font-size:0.85rem;">({capex_pct:.2f}%)</span></td></tr>
<tr style="border-top:2px solid {ORE_GOLD};"><td style="padding:9px 4px;color:{PAPER};font-weight:700;">= Net Setelah Capex</td>
    <td style="padding:9px 4px;text-align:right;color:{ORE_GOLD};font-weight:700;font-size:1.12rem;">{rupiah(net_final)}</td></tr>
</table>
    """, unsafe_allow_html=True)
    st.caption(
        f"Opex cuma {opex_pct:.1f}% dari revenue, capex cuma {capex_pct:.2f}% dari net cash flow — "
        f"persentase sekecil itu yang bikin ROI kelihatan ekstrem (lihat peringatan di bawah)."
        + (f" *(Opex di atas sudah termasuk +{rupiah(backfill_cost_total)} biaya backfill.)*" if include_backfill else "")
    )

    if res["roi_pct"] > 1000:
        st.warning(
            f"⚠️ **ROI {res['roi_pct']:,.0f}% tidak realistis** — ini bukan bug. Capex "
            f"({rupiah(capex)}) masih placeholder proposal, bukan estimasi vendor riil. "
            "Proposal sendiri sudah menandai ini secara terbuka sebagai temuan yang perlu "
            "diperbaiki di fase finalis, bukan disembunyikan. Prioritas #1 sebelum presentasi: "
            "ganti capex dengan estimasi realistis dari mentor ANTAM di sprint 13 Agustus."
        )

st.write("")
st.divider()
st.caption(
    "Prototipe rekonstruksi — dibangun ulang dari spesifikasi lengkap di proposal yang sudah "
    "disubmit (Bab IV & V) karena file kerja sesi sebelumnya tidak lagi bisa diakses. "
    "Lihat README.md untuk rincian mana yang riil/terverifikasi vs sintetis/placeholder."
)
