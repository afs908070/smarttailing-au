"""
generate_dataset.py — SmartTailing-Au synthetic TSF zone dataset

PENTING (baca sebelum pakai): breakdown per-zona (12 zona) di sini adalah
KONSTRUKSI SINTETIS BARU, bukan reproduksi file zona asli tim (file itu
tidak lagi bisa diakses di sesi ini). Yang DIJAGA SAMA PERSIS dengan
proposal yang sudah disubmit adalah angka AGREGATNYA:
    - Total tonase      : 3.220.000 ton  (1.460.000 riil + 1.760.000 estimasi)
    - Total Au terkandung: 2.239,0 kg
    - Total Ag terkandung: 74.065,4 kg
    - Rasio Ag:Au        : ~33:1 di kedua segmen (riil & estimasi)

Kenapa kadar segmen "estimasi" (2011-2026) jauh lebih rendah dari 1,3 gpt:
proposal (Bab II - Problem Statement) menyebut tren kadar bijih yang terus
menurun. Kadar 1,3 gpt Au / 43 gpt Ag di dokumen sumber (Ardha & Wahyudi
2011, tekMIRA) hanya mencirikan tonase riil 1,46 juta ton itu. Kadar segmen
estimasi diturunkan dari selisih agar totalnya pas dengan angka yang sudah
ada di proposal — ini REKONSTRUKSI, bukan angka baru yang dikarang bebas.
Detail perhitungan ada di README.md.

Koordinat pusat: area Kuasa Pertambangan (KP) Eksploitasi UBPE Pongkor,
Kec. Nanggung, Kab. Bogor — 106°30'01"BT-106°35'38"BT, 6°36'37"LS-6°43'11"LS
(sumber: skripsi ITB, digilib.itb.ac.id, jbptitbpp-gdl-rulyfranss-21882).
Sebaran 12 zona di dalam kotak ini SINTETIS untuk keperluan demo — koordinat
presisi tiap zona TSF riil belum tersedia untuk tim (perlu dari ANTAM).
"""

import numpy as np
import pandas as pd

RNG_SEED = 42
rng = np.random.default_rng(RNG_SEED)

# ---------------------------------------------------------------------------
# 1. Segmen "riil" (Ardha & Wahyudi 2011) — 5 zona, grade tinggi
# ---------------------------------------------------------------------------
N_REAL = 5
TOTAL_TON_REAL = 1_460_000
GRADE_AU_REAL = 1.3   # gpt, dari sumber riil
GRADE_AG_REAL = 43.0  # gpt, dari sumber riil (rasio Ag:Au = 33.08)

# ---------------------------------------------------------------------------
# 2. Segmen "estimasi" (throughput 2011-2026) — 7 zona, grade lebih rendah
#    Diturunkan (bukan diasumsikan bebas) agar total Au & Ag PAS dengan
#    angka yang sudah tertulis di proposal yang sudah disubmit.
# ---------------------------------------------------------------------------
N_EST = 7
TOTAL_TON_EST = 1_760_000

TARGET_TOTAL_AU_KG = 2_239.0
TARGET_TOTAL_AG_KG = 74_065.4

au_real_kg = TOTAL_TON_REAL * GRADE_AU_REAL / 1000       # 1898.0 kg
ag_real_kg = TOTAL_TON_REAL * GRADE_AG_REAL / 1000       # 62780.0 kg

au_est_kg = TARGET_TOTAL_AU_KG - au_real_kg              # sisa utk segmen estimasi
ag_est_kg = TARGET_TOTAL_AG_KG - ag_real_kg

GRADE_AU_EST = au_est_kg * 1000 / TOTAL_TON_EST           # gpt, hasil turunan
GRADE_AG_EST = ag_est_kg * 1000 / TOTAL_TON_EST            # gpt, hasil turunan

print(f"[Cek turunan] Grade segmen estimasi -> Au {GRADE_AU_EST:.4f} gpt, "
      f"Ag {GRADE_AG_EST:.4f} gpt, rasio Ag:Au {GRADE_AG_EST/GRADE_AU_EST:.2f}:1")

# ---------------------------------------------------------------------------
# 3. Bounding box konsesi KP Eksploitasi UBPE Pongkor (sumber: skripsi ITB)
# ---------------------------------------------------------------------------
LON_MIN, LON_MAX = 106.5003, 106.5939
LAT_MIN, LAT_MAX = -6.7197, -6.6103  # LS = negatif


def dms_ok():
    # sanity check konversi DMS -> desimal dari sumber
    assert abs(LON_MIN - (106 + 30/60 + 1/3600)) < 1e-3
    assert abs(LAT_MAX - -(6 + 36/60 + 37/3600)) < 1e-3


dms_ok()


def make_segment(n_zones, total_tons, grade_au, grade_ag, era_label, id_start):
    """Bikin n_zones baris dengan tonase & grade yang bervariasi per zona,
    tapi dinormalisasi/direscale supaya SUM tonase & SUM logam persis sama
    dengan target segmen (bukan cuma rata-rata pendekatan)."""
    # bobot tonase acak per zona (utk variasi visual di peta), lalu dinormalisasi
    raw_weights = rng.uniform(0.6, 1.4, size=n_zones)
    tonnage = raw_weights / raw_weights.sum() * total_tons

    # variasi grade per zona (+-15%), lalu direscale agar rata2 tertimbang == target
    grade_au_var = grade_au * rng.uniform(0.85, 1.15, size=n_zones)
    implied_au_kg = (tonnage * grade_au_var / 1000).sum()
    grade_au_var *= (total_tons * grade_au / 1000) / implied_au_kg  # rescale exact

    grade_ag_var = grade_au_var * (grade_ag / grade_au)  # jaga rasio Ag:Au per zona

    # profil per-zona: mayoritas kondisi normal, sebagian kecil "watch"/"elevated"
    # -> supaya panel peringatan dini nunjukkin variasi yang masuk akal, bukan
    # semua zona serentak merah (yang justru bikin fitur "peringatan dini"-nya
    # kelihatan nggak berguna karena semua dianggap sama-sama darurat)
    tier = rng.choice(["normal", "watch", "elevated"], size=n_zones, p=[0.65, 0.25, 0.10])
    freeboard = np.where(tier == "elevated", rng.uniform(0.2, 0.6, size=n_zones),
                 np.where(tier == "watch", rng.uniform(0.6, 1.6, size=n_zones),
                          rng.uniform(1.6, 3.5, size=n_zones)))
    rainfall_24h = np.where(tier == "elevated", rng.uniform(90, 150, size=n_zones),
                    np.where(tier == "watch", rng.uniform(45, 90, size=n_zones),
                             rng.uniform(3, 45, size=n_zones)))
    slope_mm = np.where(tier == "elevated", rng.uniform(9, 15, size=n_zones),
               np.where(tier == "watch", rng.uniform(2.5, 9, size=n_zones),
                        rng.uniform(0.1, 2.5, size=n_zones)))

    lats = rng.uniform(LAT_MIN, LAT_MAX, size=n_zones)
    lons = rng.uniform(LON_MIN, LON_MAX, size=n_zones)

    rows = []
    for i in range(n_zones):
        rows.append(dict(
            zone_id=f"TSF-{id_start + i:02d}",
            era=era_label,
            latitude=round(lats[i], 6),
            longitude=round(lons[i], 6),
            tonnage_ton=round(tonnage[i], 1),
            grade_au_gpt=round(grade_au_var[i], 4),
            grade_ag_gpt=round(grade_ag_var[i], 4),
            freeboard_m=round(freeboard[i], 2),
            rainfall_24h_mm=round(rainfall_24h[i], 1),
            slope_movement_mm=round(slope_mm[i], 2),
        ))
    return rows


rows = []
rows += make_segment(N_REAL, TOTAL_TON_REAL, GRADE_AU_REAL, GRADE_AG_REAL, "riil_2011", 1)
rows += make_segment(N_EST, TOTAL_TON_EST, GRADE_AU_EST, GRADE_AG_EST, "estimasi_2011_2026", 1 + N_REAL)

df = pd.DataFrame(rows)
df["au_content_kg"] = (df.tonnage_ton * df.grade_au_gpt / 1000).round(2)
df["ag_content_kg"] = (df.tonnage_ton * df.grade_ag_gpt / 1000).round(2)


def classify_risk(row):
    """Skala risiko sederhana (ILUSTRATIF, bukan standar teknis resmi) —
    ambil kondisi terburuk dari 3 parameter, mengikuti logika konservatif
    umum di pemantauan TSF (mis. pendekatan GISTM)."""
    score = 0
    if row.freeboard_m < 0.5:
        score = max(score, 2)
    elif row.freeboard_m < 1.5:
        score = max(score, 1)
    if row.rainfall_24h_mm > 100:
        score = max(score, 2)
    elif row.rainfall_24h_mm > 50:
        score = max(score, 1)
    if row.slope_movement_mm > 10:
        score = max(score, 2)
    elif row.slope_movement_mm > 3:
        score = max(score, 1)
    return ["Low", "Medium", "High"][score]


df["risk_category"] = df.apply(classify_risk, axis=1)

out_path = "data/tsf_zones_synthetic.csv"
df.to_csv(out_path, index=False)

print("\n=== VERIFIKASI TOTAL (harus cocok dgn proposal) ===")
print(f"Total tonase   : {df.tonnage_ton.sum():,.1f} ton  (target 3,220,000.0)")
print(f"Total Au       : {df.au_content_kg.sum():,.2f} kg  (target 2,239.0)")
print(f"Total Ag       : {df.ag_content_kg.sum():,.2f} kg  (target 74,065.4)")
print(f"Rasio Ag:Au    : {df.ag_content_kg.sum()/df.au_content_kg.sum():.2f}:1  (target ~33:1)")
print(f"\nJumlah zona: {len(df)} | Risiko: {df.risk_category.value_counts().to_dict()}")
print(f"\nDisimpan ke {out_path}")
