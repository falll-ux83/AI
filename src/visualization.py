"""Modul visualisasi grafik matplotlib untuk laporan dan presentasi Smart Cooling System."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .evaluation import EvaluationResultRow
from .fuzzy_cooling import SmartCoolingFuzzySystem

COLORS = ("#1f77b4", "#ff7f0e", "#d62728")


def plot_membership_functions(
    system: SmartCoolingFuzzySystem,
    output_path: Path,
) -> Path:
    """Membuat grafik 2x2 fungsi keanggotaan 3 input dan 1 output (Bab IV 4.2.b)."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    fig.suptitle(
        "Fungsi Keanggotaan Logika Fuzzy Mamdani - Smart Cooling System",
        fontsize=14,
        fontweight="bold",
    )

    specs = [
        (axes[0, 0], system.cpu_temp, "Suhu CPU (cpu_temp)", "Suhu CPU (°C)"),
        (axes[0, 1], system.cpu_load, "Beban CPU (cpu_load)", "Beban CPU (%)"),
        (axes[1, 0], system.room_temp, "Suhu Ruangan (room_temp)", "Suhu Ruangan (°C)"),
        (axes[1, 1], system.fan_speed, "Kecepatan Kipas (fan_speed)", "Kecepatan Kipas (RPM)"),
    ]

    for ax, var_obj, title, xlabel in specs:
        for idx, (label, term) in enumerate(var_obj.terms.items()):
            color = COLORS[idx % len(COLORS)]
            ax.plot(var_obj.universe, term.mf, label=label.capitalize(), color=color, linewidth=2.0)
            ax.fill_between(var_obj.universe, 0, term.mf, color=color, alpha=0.12)
        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.set_xlabel(xlabel)
        ax.set_ylabel("Derajat Keanggotaan μ(x)")
        ax.set_ylim(-0.05, 1.1)
        ax.grid(True, linestyle="--", alpha=0.4)
        ax.legend(loc="best")

    plt.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(output_path, dpi=200)
    plt.close(fig)
    return output_path


def plot_defuzzification_example(
    explanation: dict[str, Any],
    system: SmartCoolingFuzzySystem,
    output_path: Path,
) -> Path:
    """Memvisualisasikan agregasi Min-Max dan titik Centroid pada output RPM (Bab IV 4.2.d)."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    universe_y = explanation["universe_fan_speed"]
    aggregated = explanation["aggregated_curve"]
    centroid = explanation["centroid_rpm"]
    inputs = explanation["inputs"]

    fig, ax = plt.subplots(figsize=(10, 5))
    for idx, (label, term) in enumerate(system.fan_speed.terms.items()):
        color = COLORS[idx % len(COLORS)]
        ax.plot(universe_y, term.mf, linestyle="--", color=color, alpha=0.65, label=f"Himpunan {label.capitalize()}")

    ax.fill_between(universe_y, 0, aggregated, color="#2ca02c", alpha=0.35, label="Area Agregasi (MAX)")
    ax.plot(universe_y, aggregated, color="#1b5e20", linewidth=2.0)
    ax.axvline(
        centroid,
        color="#111111",
        linestyle="-.",
        linewidth=2.2,
        label=f"Centroid = {centroid:.2f} RPM ({explanation['category']})",
    )

    ax.set_title(
        f"Hasil Inferensi & Defuzzifikasi Centroid\n"
        f"(Suhu CPU={inputs['cpu_temp']}°C, Beban CPU={inputs['cpu_load']}%, "
        f"Suhu Ruangan={inputs['room_temp']}°C)",
        fontsize=12,
        fontweight="bold",
    )
    ax.set_xlabel("Kecepatan Kipas (RPM)")
    ax.set_ylabel("Derajat Keanggotaan μ(y)")
    ax.set_xlim(800, 3000)
    ax.set_ylim(-0.05, 1.1)
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend(loc="upper right")

    plt.tight_layout()
    fig.savefig(output_path, dpi=200)
    plt.close(fig)
    return output_path


def plot_scenario_comparison(
    rows: list[EvaluationResultRow],
    output_path: Path,
) -> Path:
    """Membuat grafik batang perbandingan Target vs Hasil Sistem pada skenario lab."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    labels = [f"S{r.scenario_id}: {r.name}" for r in rows]
    target_vals = [r.target_rpm for r in rows]
    pred_vals = [r.predicted_rpm for r in rows]

    x = np.arange(len(labels))
    width = 0.36

    fig, ax = plt.subplots(figsize=(11, 5.5))
    bars_target = ax.bar(x - width / 2, target_vals, width, label="Referensi Target (RPM)", color="#90caf9", edgecolor="#1565c0")
    bars_pred = ax.bar(x + width / 2, pred_vals, width, label="Hasil Sistem Fuzzy (RPM)", color="#ff8a65", edgecolor="#bf360c")

    for bar in bars_target:
        h = bar.get_height()
        ax.annotate(f"{h:.0f}", xy=(bar.get_x() + bar.get_width() / 2, h), xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=8)
    for bar, row in zip(bars_pred, rows):
        h = bar.get_height()
        ax.annotate(f"{h:.0f}\n({row.predicted_category})", xy=(bar.get_x() + bar.get_width() / 2, h), xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=8, fontweight="bold")

    ax.set_title("Perbandingan Kecepatan Kipas pada 5 Skenario Beban Praktikum Lab", fontsize=12, fontweight="bold")
    ax.set_ylabel("Kecepatan Kipas (RPM)")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=15, ha="right", fontsize=9)
    ax.set_ylim(0, 3300)
    ax.grid(True, axis="y", linestyle="--", alpha=0.4)
    ax.legend(loc="upper left")

    plt.tight_layout()
    fig.savefig(output_path, dpi=200)
    plt.close(fig)
    return output_path


def plot_decision_surface_3d(
    system: SmartCoolingFuzzySystem,
    output_path: Path,
) -> Path:
    """Membuat visualisasi permukaan keputusan 3D pada 3 kondisi suhu ruangan."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    cpu_temps = np.linspace(30.0, 100.0, 22)
    cpu_loads = np.linspace(0.0, 100.0, 22)
    X, Y = np.meshgrid(cpu_temps, cpu_loads)

    room_conditions = [
        (20.0, "Ruang Sejuk (20°C)"),
        (28.0, "Ruang Hangat (28°C)"),
        (36.0, "Ruang Panas (36°C)"),
    ]

    fig = plt.figure(figsize=(16, 5.2))
    fig.suptitle(
        "Permukaan Keputusan 3D (Suhu CPU & Beban CPU → Kecepatan Kipas RPM)",
        fontsize=13,
        fontweight="bold",
    )

    for idx, (room_val, subtitle) in enumerate(room_conditions, start=1):
        Z = np.zeros_like(X, dtype=float)
        for i in range(X.shape[0]):
            for j in range(X.shape[1]):
                Z[i, j] = system.compute(X[i, j], Y[i, j], room_val)

        ax = fig.add_subplot(1, 3, idx, projection="3d")
        surf = ax.plot_surface(X, Y, Z, cmap="viridis", edgecolor="none", alpha=0.9)
        ax.set_title(subtitle, fontsize=10, fontweight="bold")
        ax.set_xlabel("Suhu CPU (°C)", fontsize=8)
        ax.set_ylabel("Beban CPU (%)", fontsize=8)
        ax.set_zlabel("RPM", fontsize=8)
        ax.set_zlim(800, 3000)
        fig.colorbar(surf, ax=ax, shrink=0.55, aspect=12, pad=0.08)

    plt.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(output_path, dpi=180)
    plt.close(fig)
    return output_path


def plot_smoothness_comparison(
    system: SmartCoolingFuzzySystem,
    output_path: Path,
) -> Path:
    """Membandingkan transisi halus Fuzzy Mamdani vs kontrol konvensional step-wise (Bab I)."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temps = np.linspace(30.0, 100.0, 71)
    fuzzy_rpm = [system.compute(t, 55.0, 28.0) for t in temps]

    # Kurva konvensional step-wise 3 tingkat (kaku)
    stepwise_rpm = []
    for t in temps:
        if t < 55.0:
            stepwise_rpm.append(1100.0)
        elif t < 75.0:
            stepwise_rpm.append(1900.0)
        else:
            stepwise_rpm.append(2800.0)

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(temps, stepwise_rpm, label="Kontrol Konvensional (Step-Wise)", color="#757575", linestyle="--", linewidth=2.0)
    ax.plot(temps, fuzzy_rpm, label="Fuzzy Mamdani (Smooth & Adaptif)", color="#1976d2", linewidth=2.5)

    ax.set_title(
        "Perbandingan Responsivitas Transisi RPM: Fuzzy Mamdani vs Step-Wise\n"
        "(Beban CPU = 55%, Suhu Ruangan = 28°C)",
        fontsize=12,
        fontweight="bold",
    )
    ax.set_xlabel("Suhu CPU (°C)")
    ax.set_ylabel("Kecepatan Kipas (RPM)")
    ax.set_ylim(700, 3100)
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend(loc="upper left")

    plt.tight_layout()
    fig.savefig(output_path, dpi=200)
    plt.close(fig)
    return output_path
