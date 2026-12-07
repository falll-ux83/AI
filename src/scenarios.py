"""Definisi 5 skenario beban praktikum laboratorium pendidikan dan dataset pengujian."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class LabScenario:
    """Representasi satu skenario uji beban komputasi PC laboratorium."""

    scenario_id: int
    name: str
    description: str
    cpu_temp: float
    cpu_load: float
    room_temp: float
    target_rpm: float
    expected_category: str


# 5 Skenario utama sesuai Bab I (1.3), Bab III (3.3), dan Bab IV (4.4)
FIVE_LAB_SCENARIOS: tuple[LabScenario, ...] = (
    LabScenario(
        scenario_id=1,
        name="Kondisi Idle (Sebelum Kelas)",
        description="PC menyala tanpa aktivitas praktikum, ruang lab ber-AC sejuk.",
        cpu_temp=36.0,
        cpu_load=8.0,
        room_temp=20.0,
        target_rpm=1120.0,
        expected_category="Lambat",
    ),
    LabScenario(
        scenario_id=2,
        name="Perkantoran / Peramban Materi",
        description="Mahasiswa membuka modul PDF, browser, dan pengolah dokumen.",
        cpu_temp=48.0,
        cpu_load=32.0,
        room_temp=23.5,
        target_rpm=1420.0,
        expected_category="Lambat",
    ),
    LabScenario(
        scenario_id=3,
        name="Pemrograman Standar",
        description="Praktikum PBO / Basis Data menggunakan IDE dan server lokal.",
        cpu_temp=62.5,
        cpu_load=55.0,
        room_temp=27.0,
        target_rpm=1900.0,
        expected_category="Sedang",
    ),
    LabScenario(
        scenario_id=4,
        name="Kompilasi Kode / Simulasi",
        description="Kompilasi proyek besar, simulasi jaringan, atau rendering multimedia.",
        cpu_temp=75.0,
        cpu_load=78.0,
        room_temp=29.0,
        target_rpm=2420.0,
        expected_category="Cepat",
    ),
    LabScenario(
        scenario_id=5,
        name="Komputasi Maksimal (AC Mati)",
        description="Beban penuh saat ruang lab penuh dan pendingin ruangan tidak aktif.",
        cpu_temp=88.0,
        cpu_load=95.0,
        room_temp=36.0,
        target_rpm=2675.0,
        expected_category="Cepat",
    ),
)

# Dataset referensi 15 titik telemetri lab untuk evaluasi metrik regresi & klasifikasi (Bab IV 4.5)
# Nilai target_rpm merupakan acuan kurva pendinginan pakar untuk pengujian kinerja kontroler.
TELEMETRY_BENCHMARK_DATASET: tuple[LabScenario, ...] = FIVE_LAB_SCENARIOS + (
    LabScenario(6, "Idle Ruang Hangat", "Idle saat istirahat siang dengan AC dimatikan sebentar.", 40.0, 10.0, 28.0, 1140.0, "Lambat"),
    LabScenario(7, "Idle Ruang Panas", "PC menyala pada ruang non-AC siang hari.", 42.0, 15.0, 35.0, 1900.0, "Sedang"),
    LabScenario(8, "Browsing & Video Pembelajaran", "Streaming materi video praktikum HD.", 50.0, 40.0, 24.5, 1650.0, "Sedang"),
    LabScenario(9, "Debugging Aplikasi Web", "Menjalankan editor kode + container ringan.", 58.0, 50.0, 25.0, 1850.0, "Sedang"),
    LabScenario(10, "Query Basis Data Menengah", "Eksekusi query dan indeks tabel besar.", 60.0, 62.0, 31.0, 2220.0, "Cepat"),
    LabScenario(11, "Ujian Praktik Multitasking", "IDE + browser + VM ringan dalam ruang hangat.", 68.0, 72.0, 28.0, 2260.0, "Cepat"),
    LabScenario(12, "Pelatihan Model AI Ringan", "Beban CPU tinggi di ruangan ber-AC dingin.", 72.0, 88.0, 21.0, 2150.0, "Sedang"),
    LabScenario(13, "Kompilasi Paralel", "Build proyek C++/Java multi-thread intensif.", 78.0, 82.0, 32.0, 2600.0, "Cepat"),
    LabScenario(14, "Stress Test Awal", "Pengujian kestabilan perangkat keras laboratorium.", 82.0, 90.0, 30.0, 2650.0, "Cepat"),
    LabScenario(15, "Beban Puncak Ekstrem", "Simulasi berat berkepanjangan pada suhu ruang tinggi.", 95.0, 98.0, 38.0, 2680.0, "Cepat"),
)


def export_dataset_csv(
    scenarios: tuple[LabScenario, ...],
    output_path: Path,
) -> Path:
    """Menyimpan daftar skenario uji ke file CSV (untuk Lampiran 2 Dataset)."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "no",
                "nama_skenario",
                "suhu_cpu_c",
                "beban_cpu_persen",
                "suhu_ruangan_c",
                "target_rpm_aktual",
                "kategori_target",
                "deskripsi",
            ]
        )
        for item in scenarios:
            writer.writerow(
                [
                    item.scenario_id,
                    item.name,
                    item.cpu_temp,
                    item.cpu_load,
                    item.room_temp,
                    item.target_rpm,
                    item.expected_category,
                    item.description,
                ]
            )
    return output_path
