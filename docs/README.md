# DWICAHYOPUTRO
# 21060124120017

# Solar PV Sizing

Aplikasi desktop sederhana berbasis **Python + Flet** untuk membantu melakukan sizing awal sistem PLTS berdasarkan profil beban harian dan beberapa parameter desain.

# Scope:
aplikasi ini adalah alat estimasi awal untuk mini project Teknik Elektro, bukan software desain PLTS profesional. Nilai PSH, derating, DoD, efisiensi baterai, dan faktor sizing diperlakukan sebagai parameter/asumsi yang dapat diubah pengguna.


## 1. Problem Statement
Pengguna sering mengetahui daftar peralatan listrik yang akan digunakan, tetapi belum mengetahui berapa kebutuhan energi harian dan kapasitas dasar komponen PLTS yang diperlukan. Perhitungan manual berulang dapat menyebabkan kesalahan pada konversi daya, energi, pembagian terhadap Peak Sun Hours (PSH), serta pembulatan jumlah panel.

Aplikasi ini mengubah data beban menjadi estimasi:
- energi listrik harian,
- daya puncak beban,
- kebutuhan daya array PV,
- jumlah panel,
- kapasitas baterai untuk sistem dengan penyimpanan,
- rekomendasi kapasitas inverter,
- indikator apakah kebutuhan daya/energi masih berada dalam batas input desain.


## 2. Tujuan
1. Menerima input beban listrik secara terstruktur.
2. Memvalidasi input agar tidak kosong, negatif, atau tidak masuk akal.
3. Menghitung energi harian dan daya puncak.
4. Menghitung kebutuhan dasar array PV.
5. Menghitung estimasi baterai dan inverter.
6. Menampilkan hasil beserta satuan dan interpretasi singkat.
7. Memisahkan UI dari business logic agar mudah diuji.


## 3. Alur Aplikasi
```text
Input beban + parameter (raw string, koma → titik dinormalisasi)
    ↓
find_empty_fields (input_service.py) → jika ada kosong → raise TypeError(PESAN_FIELD_KOSONG) → banner
    ↓ (jika lengkap)
parse_angka/parse_bulat → 0.0 jika huruf/salah format → validate_load/validate_system (validation.py)
    ↓ (jika ada error validasi → pesan spesifik per field)
sizing_from_raw → calculate_sizing → SizingResult
    ↓
build_extra_results + build_note_card (result_cards.py) → tampilkan hasil
```

Reset: `kolom_hasil.controls.clear()` → semua card + catatan hilang; Hitung lagi → muncul kembali.


## 4. Input

### Profil beban
Setiap perangkat memiliki:
- nama perangkat,
- daya per perangkat (W),
- jumlah,
- durasi penggunaan per hari (jam).

### Parameter sistem
- PSH / Insolasi (jam/hari) — key `psh`,
- Derating Factor (0 < x ≤ 1) — key `derating`,
- Kapasitas Panel (Wp) — key `panel_power`,
- Cadangan Otonomi / Autonomy (hari, ≥ 0) — key `autonomy`,
- DoD Baterai (0 < x ≤ 1) — key `dod`,
- Efisiensi Baterai (0 < x ≤ 1) — key `batt_eff`,
- Margin Inverter (≥ 1, contoh 1.25) — key `inverter_margin`.


## 5. Output
Hasil akan ditampilkan setelah menekan tombol "Hitung"

- **Ringkasan Sizing** — bar chart Energi Harian (Wh/hari), Kebutuhan PV (Wp), Baterai (Wh), Inverter (W)
- **Rekomendasi Komponen** — rekomendasi komponen yang bisa digunakan
- **Detail Perhitungan** (collapsible) Energi Harian/Jumlah Panel/Inverter, Kebutuhan PV/Baterai
- **Catatan Sizing** 


## 6. Library
Library eksternal:
- **Flet** — antarmuka desktop/web.

Library Python standard:
- `math`
- `dataclasses`
- `typing`
- `unittest`


Instalasi:

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Kemudian:

```bash
pip install -r requirements.txt
```

Jalankan:

```bash
python main.py
```

## 7. Pengujian Minimum
Aplikasi harus memiliki minimal:
1. Input normal.
2. Input berbeda.
3. Input tidak valid yang tidak menyebabkan aplikasi crash.


## 8. Batasan
Versi mini project tidak mencakup:
- desain string/parallel panel secara detail,
- opsi memilih lokasi secara real menggunakan leaflet map untuk mengambil data PSH
- simulasi shading,
- analisis temperatur,
- MPPT controller selection,
- voltage drop kabel,
- proteksi DC/AC,
- economic analysis,
- simulasi tahunan.

Fitur tersebut dapat menjadi pengembangan lanjutan, tetapi tidak diperlukan untuk memenuhi scope utama.
