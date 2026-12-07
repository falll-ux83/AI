# Smart Cooling System Berbasis Logika Fuzzy Mamdani

Implementasi Python untuk **Laporan Project Mini UTS Mata Kuliah Kecerdasan Buatan**:
> *Sistem Pengaturan Kecepatan Kipas Pendingin PC (Smart Cooling System) Berbasis Logika Fuzzy Mamdani untuk Optimalisasi Kinerja Perangkat Keras Laboratorium Pendidikan*

Program Studi Pendidikan Komputer, Fakultas Keguruan dan Ilmu Pendidikan, Universitas Mulawarman (2026).

---

## Tim Penyusun

| No | Nama | NIM | Peran |
|---:|---|---|---|
| 1 | Nuril Rahmadian Hidayat | 2305176058 | Perancang Model Fuzzy Mamdani & Implementasi Kode Python |
| 2 | Falah Akbar | 2305176053 | Pengelola Repositori GitHub, Visualisasi Grafik & Pengujian Skenario Sistem |
| 3 | Anas Maulana | 2305176047 | Penyusun 27 Rule Base, Perhitungan Manual & Evaluasi Metrik |
| 4 | Maulana Al-Farizi | 2305176062 | Penyusun Laporan Utama (Bab I–V), Kajian Pustaka & Penyelarasan Format |
| 5 | Achmad Suriadinata | 2305176069 | Pembuat Slide Presentasi, Demonstrasi Sistem & Publikasi Video YouTube |

---

## Arsitektur Sistem Fuzzy Mamdani

- **Variabel Input 1 — Suhu CPU (`cpu_temp`, 30 – 100 °C)**:
  - `Dingin`: Trapesium `[30, 30, 45, 55]`
  - `Normal`: Segitiga `[45, 62.5, 80]`
  - `Panas`: Trapesium `[70, 82, 100, 100]`
- **Variabel Input 2 — Beban CPU (`cpu_load`, 0 – 100%)**:
  - `Rendah`: Trapesium `[0, 0, 25, 45]`
  - `Sedang`: Segitiga `[30, 55, 80]`
  - `Tinggi`: Trapesium `[65, 85, 100, 100]`
- **Variabel Input 3 — Suhu Ruangan (`room_temp`, 18 – 40 °C)**:
  - `Sejuk`: Trapesium `[18, 18, 22, 26]`
  - `Hangat`: Segitiga `[23, 28, 33]`
  - `Panas`: Trapesium `[30, 34, 40, 40]`
- **Variabel Output — Kecepatan Kipas (`fan_speed`, 800 – 3000 RPM)**:
  - `Lambat`: Trapesium `[800, 800, 1100, 1550]`
  - `Sedang`: Segitiga `[1350, 1900, 2450]`
  - `Cepat`: Trapesium `[2200, 2600, 3000, 3000]`
- **Basis Aturan**: 27 aturan IF-THEN lengkap (3 × 3 × 3 kombinasi).
- **Inferensi & Defuzzifikasi**: Mamdani Min-Max dengan metode **Centroid (COG)**.

---

## Struktur Proyek

```text
smart-cooling-fuzzy/
├── main.py                  # CLI utama (simulasi penuh, prediksi tunggal, mode interaktif)
├── requirements.txt         # Dependensi Python (numpy, scipy, scikit-fuzzy, matplotlib)
├── src/
│   ├── __init__.py
│   ├── fuzzy_cooling.py     # Model Fuzzy Mamdani, 27 rule base, & perhitungan manual
│   ├── scenarios.py         # 5 skenario lab utama + 15 data benchmark & ekspor CSV
│   ├── evaluation.py        # Perhitungan MAE, MSE, RMSE, R², dan akurasi kategori
│   └── visualization.py     # Generator 5 grafik matplotlib untuk laporan & slide
├── tests/
│   └── test_fuzzy_cooling.py
├── data/                    # Dataset CSV hasil ekspor
└── outputs/                 # Tabel evaluasi CSV, ringkasan Markdown, & grafik PNG
```

---

## Cara Instalasi & Menjalankan

### 1. Aktifkan Virtual Environment & Instal Dependensi
```powershell
python -m venv --system-site-packages .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Jalankan Simulasi Penuh (Laporan, CSV, & Grafik)
```powershell
python main.py
```
Perintah ini menghasilkan:
- Contoh perhitungan manual langkah-demi-langkah (Bab IV 4.2.d)
- Tabel pengujian 5 skenario lab & metrik evaluasi 15 data (Bab IV 4.4 & 4.5)
- File `data/dataset_telemetri_lab.csv`, `outputs/hasil_pengujian_5_skenario.csv`, `outputs/hasil_evaluasi_15_data.csv`, dan `outputs/ringkasan_hasil_laporan.md`
- 5 grafik siap lampir di `outputs/figures/`:
  1. `01_membership_functions.png`
  2. `02_defuzzification_example.png`
  3. `03_scenario_comparison.png`
  4. `04_decision_surface_3d.png`
  5. `05_smoothness_comparison.png`

### 3. Mode Lainnya
```powershell
# Prediksi 1 kasus spesifik (Suhu CPU, Beban CPU, Suhu Ruangan)
python main.py --predict 68 72 28

# Mode interaktif untuk demonstrasi langsung
python main.py --interactive

# Tampilkan seluruh 27 rule base
python main.py --rules
```

### 4. Jalankan Unit Test
```powershell
python -m unittest discover -s tests -v
```
