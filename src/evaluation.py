"""Modul pengujian skenario dan evaluasi metrik kinerja sistem (Bab IV 4.4 & 4.5)."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .fuzzy_cooling import SmartCoolingFuzzySystem, classify_fan_speed
from .scenarios import LabScenario


@dataclass(frozen=True)
class EvaluationResultRow:
    """Hasil pengujian satu skenario pada sistem fuzzy."""

    scenario_id: int
    name: str
    cpu_temp: float
    cpu_load: float
    room_temp: float
    target_rpm: float
    predicted_rpm: float
    absolute_error: float
    expected_category: str
    predicted_category: str
    note: str


@dataclass(frozen=True)
class EvaluationMetrics:
    """Metrik evaluasi regresi dan akurasi kategori (Bab IV 4.5)."""

    sample_count: int
    mae: float
    mse: float
    rmse: float
    r2: float
    max_error: float
    category_accuracy: float


def evaluate_scenarios(
    system: SmartCoolingFuzzySystem,
    scenarios: tuple[LabScenario, ...],
) -> tuple[list[EvaluationResultRow], EvaluationMetrics]:
    """Menjalankan simulasi pada daftar skenario dan menghitung metrik evaluasi."""
    rows: list[EvaluationResultRow] = []
    y_true: list[float] = []
    y_pred: list[float] = []
    cat_matches = 0

    for sc in scenarios:
        pred_rpm = system.compute(sc.cpu_temp, sc.cpu_load, sc.room_temp)
        pred_cat = classify_fan_speed(pred_rpm)
        abs_err = abs(sc.target_rpm - pred_rpm)
        matched = pred_cat == sc.expected_category
        if matched:
            cat_matches += 1

        note = (
            f"Sesuai ({pred_cat})"
            if matched
            else f"Transisi ({pred_cat} vs target {sc.expected_category})"
        )

        rows.append(
            EvaluationResultRow(
                scenario_id=sc.scenario_id,
                name=sc.name,
                cpu_temp=sc.cpu_temp,
                cpu_load=sc.cpu_load,
                room_temp=sc.room_temp,
                target_rpm=sc.target_rpm,
                predicted_rpm=pred_rpm,
                absolute_error=abs_err,
                expected_category=sc.expected_category,
                predicted_category=pred_cat,
                note=note,
            )
        )
        y_true.append(sc.target_rpm)
        y_pred.append(pred_rpm)

    y_true_arr = np.array(y_true, dtype=float)
    y_pred_arr = np.array(y_pred, dtype=float)
    errors = y_true_arr - y_pred_arr

    mae = float(np.mean(np.abs(errors)))
    mse = float(np.mean(errors**2))
    rmse = float(np.sqrt(mse))
    ss_res = float(np.sum(errors**2))
    ss_tot = float(np.sum((y_true_arr - np.mean(y_true_arr)) ** 2))
    r2 = float(1.0 - (ss_res / ss_tot)) if ss_tot > 0.0 else 1.0
    max_error = float(np.max(np.abs(errors)))
    category_accuracy = (cat_matches / len(scenarios)) * 100.0 if scenarios else 0.0

    metrics = EvaluationMetrics(
        sample_count=len(scenarios),
        mae=mae,
        mse=mse,
        rmse=rmse,
        r2=r2,
        max_error=max_error,
        category_accuracy=category_accuracy,
    )
    return rows, metrics


def export_evaluation_csv(
    rows: list[EvaluationResultRow],
    output_path: Path,
) -> Path:
    """Mengekspor tabel hasil pengujian sistem ke CSV (untuk Bab IV 4.4 & Lampiran)."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "no",
                "skenario",
                "suhu_cpu_c",
                "beban_cpu_persen",
                "suhu_ruangan_c",
                "hasil_aktual_rpm",
                "hasil_sistem_rpm",
                "selisih_absolut_rpm",
                "kategori_aktual",
                "kategori_sistem",
                "keterangan",
            ]
        )
        for row in rows:
            writer.writerow(
                [
                    row.scenario_id,
                    row.name,
                    row.cpu_temp,
                    row.cpu_load,
                    row.room_temp,
                    round(row.target_rpm, 2),
                    round(row.predicted_rpm, 2),
                    round(row.absolute_error, 2),
                    row.expected_category,
                    row.predicted_category,
                    row.note,
                ]
            )
    return output_path
