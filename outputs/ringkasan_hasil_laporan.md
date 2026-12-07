# Ringkasan Hasil Simulasi Smart Cooling System (Siap Salin ke Bab IV)

## 1. Contoh Perhitungan Manual (Bab IV 4.2.d)
- **Input**: Suhu CPU = `50.0 °C`, Beban CPU = `40.0 %`, Suhu Ruangan = `24.5 °C`
- **Fuzzifikasi**:
  - `cpu_temp`: Dingin = `0.5000`, Normal = `0.2857`, Panas = `0.0000`
  - `cpu_load`: Rendah = `0.2500`, Sedang = `0.4000`, Tinggi = `0.0000`
  - `room_temp`: Sejuk = `0.3750`, Hangat = `0.3000`, Panas = `0.0000`
- **Aturan Aktif (α-predikat > 0)**:
  - **R1**: min(0.5000, 0.2500, 0.3750) = `0.2500` → `Lambat`
  - **R2**: min(0.5000, 0.2500, 0.3000) = `0.2500` → `Lambat`
  - **R4**: min(0.5000, 0.4000, 0.3750) = `0.3750` → `Lambat`
  - **R5**: min(0.5000, 0.4000, 0.3000) = `0.3000` → `Sedang`
  - **R10**: min(0.2857, 0.2500, 0.3750) = `0.2500` → `Lambat`
  - **R11**: min(0.2857, 0.2500, 0.3000) = `0.2500` → `Sedang`
  - **R13**: min(0.2857, 0.4000, 0.3750) = `0.2857` → `Sedang`
  - **R14**: min(0.2857, 0.4000, 0.3000) = `0.2857` → `Sedang`
- **Agregasi MAX**: Lambat = `0.3750`, Sedang = `0.3000`, Cepat = `0.0000`
- **Defuzzifikasi Centroid**: `1542.98 RPM` (Kategori: **Sedang**)

## 2. Tabel Hasil Pengujian 5 Skenario Utama (Bab IV 4.4)

| No | Input/Data | Hasil Aktual (Target) | Hasil Sistem (Fuzzy) | Keterangan |
|---:|---|---:|---:|---|
| 1 | Kondisi Idle (Sebelum Kelas) (CPU 36.0°C, Load 8.0%, Ruang 20.0°C) | 1120 RPM | 1078.57 RPM | Sesuai (Lambat) |
| 2 | Perkantoran / Peramban Materi (CPU 48.0°C, Load 32.0%, Ruang 23.5°C) | 1420 RPM | 1274.68 RPM | Sesuai (Lambat) |
| 3 | Pemrograman Standar (CPU 62.5°C, Load 55.0%, Ruang 27.0°C) | 1900 RPM | 1900.00 RPM | Sesuai (Sedang) |
| 4 | Kompilasi Kode / Simulasi (CPU 75.0°C, Load 78.0%, Ruang 29.0°C) | 2420 RPM | 2484.02 RPM | Sesuai (Cepat) |
| 5 | Komputasi Maksimal (AC Mati) (CPU 88.0°C, Load 95.0%, Ruang 36.0°C) | 2675 RPM | 2688.89 RPM | Sesuai (Cepat) |

## 3. Hasil Evaluasi Metrik pada 15 Data Telemetri Lab (Bab IV 4.5)
- **MAE**: `49.10 RPM`
- **MSE**: `4106.99 RPM²`
- **RMSE**: `64.09 RPM`
- **R²**: `0.9846`
- **Akurasi Kategori**: `86.7%`