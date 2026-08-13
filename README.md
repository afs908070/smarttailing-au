# SmartTailing-Au — Prototipe (rekonstruksi)

ANTAM Hackathon 2026 — Young Mining Innovators · Tim Assalamualaikum ANTAM (ITSB)

## Konteks penting
File kerja sesi sebelumnya (app.py, dataset zona, dll.) tidak lagi bisa diakses di
sesi chat ini. Prototipe ini **dibangun ulang dari nol**, tapi dikalibrasi ketat
supaya semua **angka agregat** persis sama dengan yang sudah tertulis di proposal
yang sudah disubmit — karena juri kemungkinan besar akan membandingkan demo dengan
dokumen yang sudah mereka baca.

## Cara menjalankan
```bash
pip install -r requirements.txt
streamlit run app.py
```
Sudah dites headless (`streamlit run` + cek HTTP 200 + cek log, tanpa traceback) —
lihat tidak ada error saat start. Tetap **coba jalankan sendiri sebelum sprint**,
idealnya juga dari laptop yang akan dipakai demo.

## Yang REAL / terverifikasi (dari proposal & sumber primer)
- Lokasi: area KP Eksploitasi UBPE Pongkor, Kec. Nanggung, Kab. Bogor — koordinat
  dari skripsi ITB (106°30'01"-106°35'38"BT, 6°36'37"-6°43'11"LS)
- Total tonase 3,22 juta ton (1,46 juta ton riil Ardha & Wahyudi 2011 + 1,76 juta
  ton estimasi throughput 2011-2026)
- Kadar bulk 1,3 gpt Au / 43 gpt Ag pada tonase riil (rasio Ag:Au 33:1)
- Model recovery: baseline 30%, Roasting +55pp → 85%, Bioleaching +50pp → 80%
- Skenario acuan bisnis: revenue ±Rp7,4 T, opex ±Rp483 M @ capex placeholder
  Rp50 M → ROI >13.000% (sengaja ditampilkan sebagai temuan terbuka, bukan bug)
- Harga emas Antam 8 Agustus 2026: Rp2.690.000/gram — **sudah saya update** jadi
  default di kalkulator (naik ±2,9% dari harga 14 Juli di proposal, dipicu
  ekspektasi suku bunga The Fed & tensi Timur Tengah)

## Yang SINTETIS / PLACEHOLDER (perlu data riil di sprint 13 Agustus)
- **Breakdown 12 zona TSF** (koordinat, tonase per zona, kadar per zona) — total
  agregatnya dijaga sama persis dgn proposal, tapi sebaran per-zona ini konstruksi
  baru, bukan reproduksi data zona asli tim (lihat komentar di `data/generate_dataset.py`
  untuk metodologi kalibrasinya)
- **Data pemantauan** (freeboard, curah hujan 24 jam, indikasi pergerakan lereng) —
  ilustratif, menunggu integrasi sensor/data riil ANTAM
- **Harga perak** — masih pakai Rp38.900/gram dari proposal (14 Juli), BELUM saya
  verifikasi ulang. Cek harga terbaru sebelum presentasi.
- **Capex Rp50 M** — placeholder eksplisit dari proposal, bukan estimasi vendor
- **Opex Rp150.000/ton** — dikalibrasi supaya cocok dengan angka ±Rp483 M di
  proposal, bukan quote vendor riil
- **Discount rate, umur proyek** — asumsi ilustratif untuk NPV/payback (fitur baru,
  belum ada di proposal asli)
- **Koefisien sensitivitas** fraksi halus/dosis sianida/waktu tinggal di modul
  Recovery Simulation — titik acuan (75%, 0,5 kg/ton, +8 jam) dikalibrasi persis ke
  85%/80%/30%, tapi respons di luar titik itu ilustratif

## Struktur file
```
app.py                          <- app utama, 3 tab (GIS / Recovery / Business Case)
data/generate_dataset.py        <- generator dataset 12 zona (baca komentar di dalamnya)
data/tsf_zones_synthetic.csv    <- output generator, dipakai app.py
requirements.txt
```

## Prioritas update di sprint (13 Agustus) — sinkron dengan roadmap proposal Bab 7.4
1. Ganti dataset 12 zona dengan data riil ANTAM kalau diberi akses (tinggal replace
   `data/tsf_zones_synthetic.csv` dengan format kolom yang sama)
2. Ganti capex placeholder dengan estimasi mentor/vendor
3. Update harga perak
4. Kalau dapat data uji metalurgi skala kecil, kalibrasi ulang koefisien recovery
