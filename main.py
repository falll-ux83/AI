"""CLI utama Smart Cooling System berbasis Logika Fuzzy Mamdani.

Menyediakan simulasi penuh untuk laporan & demonstrasi:
- Perhitungan manual langkah-demi-langkah (Fuzzifikasi, Min-Max, Centroid)
- Pengujian 5 skenario beban praktikum & benchmark 15 data telemetri
- Evaluasi metrik (MAE, MSE, RMSE, R^2, Akurasi Kategori)
- Ekspor grafik matplotlib & file CSV/Markdown untuk Lampiran Laporan
- Mode interaktif untuk demonstrasi langsung
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from src.evaluation import EvaluationMetrics, EvaluationResultRow, evaluate_scenarios, export_evaluation_csv
from src.fuzzy_cooling import RULE_DEFINITIONS, SmartCoolingFuzzySystem
from src.scenarios import FIVE_LAB_SCENARIOS, TELEMETRY_BENCHMARK_DATASET, export_dataset_csv
from src.visualization import (
    plot_decision_surface_3d,
    plot_defuzzification_example,
    plot_membership_functions,
    plot_scenario_comparison,
    plot_smoothness_comparison,
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"
FIGURES_DIR = OUTPUT_DIR / "figures"

# Contoh kasus default dengan overlap di seluruh variabel input untuk Bab IV 4.2.d
DEFAULT_EXAMPLE_CASE = (50.0, 40.0, 24.5)


def print_header(title: str) -> None:
    """Mencetak header bagian pada terminal."""
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


def print_rules() -> None:
    """Menampilkan 27 aturan IF-THEN lengkap sesuai Bab IV Bagian 4.2.c."""
    print_header("DAFTAR 27 RULE BASE LOGIKA FUZZY MAMDANI")
    for rule in RULE_DEFINITIONS:
        print(f"  {rule.rule_id:02d}. {rule.to_text()}")


def print_manual_calculation(explanation: dict[str, Any]) -> None:
    """Menampilkan rincian perhitungan Mamdani langkah demi langkah."""
    inputs = explanation["inputs"]
    print_header(
        f"CONTOH PERHITUNGAN MANUAL (Suhu CPU={inputs['cpu_temp']}°C, "
        f"Beban CPU={inputs['cpu_load']}%, Suhu Ruangan={inputs['room_temp']}°C)"
    )

    print("\n[1] TAHAP FUZZIFIKASI (Derajat Keanggotaan μ)")
    for var_name, terms in explanation["fuzzification"].items():
        formatted = ", ".join(f"{k.capitalize()}={v:.4f}" for k, v in terms.items())
        print(f"  - {var_name:<10}: {formatted}")

    print("\n[2] TAHAP INFERENSI (Operator AND = MIN / α-predikat)")
    for item in explanation["active_rules"]:
        print(
            f"  - R{item['rule_id']:02d} -> min({item['mu_cpu_temp']:.4f}, "
            f"{item['mu_cpu_load']:.4f}, {item['mu_room_temp']:.4f}) = "
            f"{item['alpha']:.4f} => Kipas {item['consequent'].capitalize()}"
        )

    print("\n[3] TAHAP AGREGASI (Operator MAX per Himpunan Output)")
    agg = explanation["aggregated_alpha"]
    print(
        f"  - Lambat = {agg['lambat']:.4f} | "
        f"Sedang = {agg['sedang']:.4f} | "
        f"Cepat = {agg['cepat']:.4f}"
    )

    print("\n[4] TAHAP DEFUZZIFIKASI (Centroid / Center of Gravity)")
    print(f"  - Hasil Centroid Manual : {explanation['centroid_rpm']:.2f} RPM")
    print(f"  - Hasil skfuzzy.control : {explanation['skfuzzy_rpm']:.2f} RPM")
    print(f"  - Kategori Kecepatan    : {explanation['category']}")


def print_scenario_table(rows: list[EvaluationResultRow], title: str) -> None:
    """Mencetak tabel hasil pengujian skenario ke terminal."""
    print_header(title)
    header = (
        f"{'No':<3} | {'Skenario':<30} | {'Input (CPU°C/Load%/Room°C)':<27} | "
        f"{'Target':<8} | {'Sistem':<8} | {'Kategori':<8}"
    )
    print(header)
    print("-" * len(header))
    for r in rows:
        inp_str = f"{r.cpu_temp:>4.1f}°C / {r.cpu_load:>4.1f}% / {r.room_temp:>4.1f}°C"
        print(
            f"{r.scenario_id:<3} | {r.name:<30} | {inp_str:<27} | "
            f"{r.target_rpm:>8.2f} | {r.predicted_rpm:>8.2f} | {r.predicted_category:<8}"
        )


def print_metrics(metrics: EvaluationMetrics) -> None:
    """Mencetak ringkasan metrik evaluasi regresi & kategori (Bab IV 4.5)."""
    print_header(f"EVALUASI METRIK SISTEM ({metrics.sample_count} DATA UJI)")
    print(f"  - MAE  (Mean Absolute Error)      : {metrics.mae:.2f} RPM")
    print(f"  - MSE  (Mean Squared Error)       : {metrics.mse:.2f} RPM²")
    print(f"  - RMSE (Root Mean Squared Error)  : {metrics.rmse:.2f} RPM")
    print(f"  - R²   (Koefisien Determinasi)    : {metrics.r2:.4f}")
    print(f"  - Selisih Maksimum                : {metrics.max_error:.2f} RPM")
    print(f"  - Akurasi Kategori Linguistik     : {metrics.category_accuracy:.1f}%")


def export_markdown_summary(
    explanation: dict[str, Any],
    five_rows: list[EvaluationResultRow],
    metrics_15: EvaluationMetrics,
    output_path: Path,
) -> Path:
    """Menulis ringkasan angka & tabel siap pakai untuk Bab IV laporan."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    inp = explanation["inputs"]

    lines = [
        "# Ringkasan Hasil Simulasi Smart Cooling System (Siap Salin ke Bab IV)",
        "",
        "## 1. Contoh Perhitungan Manual (Bab IV 4.2.d)",
        f"- **Input**: Suhu CPU = `{inp['cpu_temp']} °C`, Beban CPU = `{inp['cpu_load']} %`, Suhu Ruangan = `{inp['room_temp']} °C`",
        "- **Fuzzifikasi**:",
    ]
    for var_name, terms in explanation["fuzzification"].items():
        terms_str = ", ".join(f"{k.capitalize()} = `{v:.4f}`" for k, v in terms.items())
        lines.append(f"  - `{var_name}`: {terms_str}")

    lines.append("- **Aturan Aktif (α-predikat > 0)**:")
    for item in explanation["active_rules"]:
        lines.append(
            f"  - **R{item['rule_id']}**: min({item['mu_cpu_temp']:.4f}, "
            f"{item['mu_cpu_load']:.4f}, {item['mu_room_temp']:.4f}) = "
            f"`{item['alpha']:.4f}` → `{item['consequent'].capitalize()}`"
        )

    agg = explanation["aggregated_alpha"]
    lines.extend(
        [
            f"- **Agregasi MAX**: Lambat = `{agg['lambat']:.4f}`, Sedang = `{agg['sedang']:.4f}`, Cepat = `{agg['cepat']:.4f}`",
            f"- **Defuzzifikasi Centroid**: `{explanation['skfuzzy_rpm']:.2f} RPM` (Kategori: **{explanation['category']}**)",
            "",
            "## 2. Tabel Hasil Pengujian 5 Skenario Utama (Bab IV 4.4)",
            "",
            "| No | Input/Data | Hasil Aktual (Target) | Hasil Sistem (Fuzzy) | Keterangan |",
            "|---:|---|---:|---:|---|",
        ]
    )
    for r in five_rows:
        inp_cell = f"{r.name} (CPU {r.cpu_temp}°C, Load {r.cpu_load}%, Ruang {r.room_temp}°C)"
        lines.append(
            f"| {r.scenario_id} | {inp_cell} | {r.target_rpm:.0f} RPM | "
            f"{r.predicted_rpm:.2f} RPM | {r.note} |"
        )

    lines.extend(
        [
            "",
            "## 3. Hasil Evaluasi Metrik pada 15 Data Telemetri Lab (Bab IV 4.5)",
            f"- **MAE**: `{metrics_15.mae:.2f} RPM`",
            f"- **MSE**: `{metrics_15.mse:.2f} RPM²`",
            f"- **RMSE**: `{metrics_15.rmse:.2f} RPM`",
            f"- **R²**: `{metrics_15.r2:.4f}`",
            f"- **Akurasi Kategori**: `{metrics_15.category_accuracy:.1f}%`",
        ]
    )

    output_path.write_text("\n".join(lines), encoding="utf-8")
    return output_path


def run_full_pipeline(system: SmartCoolingFuzzySystem) -> None:
    """Menjalankan simulasi lengkap, evaluasi, ekspor CSV, dan grafik matplotlib."""
    print_header("SMART COOLING SYSTEM - LOGIKA FUZZY MAMDANI (PENDIDIKAN KOMPUTER UNMUL)")
    print("Menginisialisasi 3 variabel input, 1 variabel output, dan 27 aturan linguistik...")

    explanation = system.explain_calculation(*DEFAULT_EXAMPLE_CASE)
    print_manual_calculation(explanation)

    five_rows, five_metrics = evaluate_scenarios(system, FIVE_LAB_SCENARIOS)
    print_scenario_table(five_rows, "HASIL PENGUJIAN 5 SKENARIO BEBAN PRAKTIKUM LAB (BAB IV 4.4)")

    all_rows, all_metrics = evaluate_scenarios(system, TELEMETRY_BENCHMARK_DATASET)
    print_metrics(all_metrics)

    # Ekspor dataset & hasil
    dataset_csv = export_dataset_csv(
        TELEMETRY_BENCHMARK_DATASET, DATA_DIR / "dataset_telemetri_lab.csv"
    )
    eval_5_csv = export_evaluation_csv(five_rows, OUTPUT_DIR / "hasil_pengujian_5_skenario.csv")
    eval_15_csv = export_evaluation_csv(all_rows, OUTPUT_DIR / "hasil_evaluasi_15_data.csv")
    summary_md = export_markdown_summary(
        explanation, five_rows, all_metrics, OUTPUT_DIR / "ringkasan_hasil_laporan.md"
    )

    # Ekspor grafik matplotlib
    fig1 = plot_membership_functions(system, FIGURES_DIR / "01_membership_functions.png")
    fig2 = plot_defuzzification_example(
        explanation, system, FIGURES_DIR / "02_defuzzification_example.png"
    )
    fig3 = plot_scenario_comparison(five_rows, FIGURES_DIR / "03_scenario_comparison.png")
    fig4 = plot_decision_surface_3d(system, FIGURES_DIR / "04_decision_surface_3d.png")
    fig5 = plot_smoothness_comparison(system, FIGURES_DIR / "05_smoothness_comparison.png")

    print_header("FILE OUTPUT YANG DIHASILKAN")
    for path in (
        dataset_csv,
        eval_5_csv,
        eval_15_csv,
        summary_md,
        fig1,
        fig2,
        fig3,
        fig4,
        fig5,
    ):
        print(f"  - {path.relative_to(BASE_DIR)}")
    print(f"\nRingkasan siap salin untuk Bab IV tersimpan di: {summary_md}")


def run_interactive(system: SmartCoolingFuzzySystem) -> None:
    """Mode simulasi interaktif melalui terminal untuk demonstrasi sistem."""
    print_header("MODE INTERAKTIF SMART COOLING SYSTEM")
    print("Masukkan nilai sensor PC laboratorium (ketik 'q' untuk keluar).")
    print("Rentang valid: Suhu CPU [30..100°C], Beban CPU [0..100%], Suhu Ruangan [18..40°C]\n")

    while True:
        raw_ct = input("Suhu CPU (°C)     : ").strip()
        if raw_ct.lower() in {"q", "quit", "exit"}:
            print("Keluar dari mode interaktif.")
            break
        raw_cl = input("Beban CPU (%)     : ").strip()
        raw_rt = input("Suhu Ruangan (°C) : ").strip()
        try:
            explanation = system.explain_calculation(
                float(raw_ct), float(raw_cl), float(raw_rt)
            )
            print_manual_calculation(explanation)
        except ValueError as exc:
            print(f"[Error Input] {exc}\n")


def parse_args() -> argparse.Namespace:
    """Mengurai argumen CLI."""
    parser = argparse.ArgumentParser(
        description="Smart Cooling System Berbasis Logika Fuzzy Mamdani (Python + scikit-fuzzy)"
    )
    parser.add_argument(
        "--predict",
        nargs=3,
        type=float,
        metavar=("CPU_TEMP", "CPU_LOAD", "ROOM_TEMP"),
        help="Hitung kecepatan kipas (RPM) dan rincian Mamdani untuk 1 input spesifik.",
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Jalankan mode simulasi interaktif di terminal.",
    )
    parser.add_argument(
        "--rules",
        action="store_true",
        help="Tampilkan seluruh 27 rule base IF-THEN.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    system = SmartCoolingFuzzySystem()

    if args.rules:
        print_rules()
        return

    if args.predict is not None:
        explanation = system.explain_calculation(*args.predict)
        print_manual_calculation(explanation)
        return

    if args.interactive:
        run_interactive(system)
        return

    run_full_pipeline(system)


if __name__ == "__main__":
    main()
