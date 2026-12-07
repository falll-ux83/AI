"""Implementasi Sistem Pengaturan Kecepatan Kipas Pendingin PC (Smart Cooling System)
berbasis Logika Fuzzy Mamdani menggunakan pustaka scikit-fuzzy (skfuzzy).

Spesifikasi variabel, fungsi keanggotaan, dan 27 rule base disesuaikan sepenuhnya
dengan Laporan Project Mini UTS Kecerdasan Buatan - Pendidikan Komputer FKIP UNMUL (2026).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl


@dataclass(frozen=True)
class RuleSpec:
    """Representasi satu aturan linguistik IF-THEN pada rule base Mamdani."""

    rule_id: int
    cpu_temp: str
    cpu_load: str
    room_temp: str
    fan_speed: str

    def to_text(self) -> str:
        """Mengembalikan teks aturan lengkap dalam format laporan."""
        return (
            f"IF Suhu CPU = {self.cpu_temp.capitalize()} "
            f"AND Beban CPU = {self.cpu_load.capitalize()} "
            f"AND Suhu Ruangan = {self.room_temp.capitalize()} "
            f"THEN Kecepatan Kipas = {self.fan_speed.capitalize()}"
        )


# 27 Rule Base lengkap sesuai Bab IV Bagian 4.2.c (halaman 12-14 laporan)
RULE_DEFINITIONS: tuple[RuleSpec, ...] = (
    RuleSpec(1, "dingin", "rendah", "sejuk", "lambat"),
    RuleSpec(2, "dingin", "rendah", "hangat", "lambat"),
    RuleSpec(3, "dingin", "rendah", "panas", "sedang"),
    RuleSpec(4, "dingin", "sedang", "sejuk", "lambat"),
    RuleSpec(5, "dingin", "sedang", "hangat", "sedang"),
    RuleSpec(6, "dingin", "sedang", "panas", "sedang"),
    RuleSpec(7, "dingin", "tinggi", "sejuk", "sedang"),
    RuleSpec(8, "dingin", "tinggi", "hangat", "sedang"),
    RuleSpec(9, "dingin", "tinggi", "panas", "cepat"),
    RuleSpec(10, "normal", "rendah", "sejuk", "lambat"),
    RuleSpec(11, "normal", "rendah", "hangat", "sedang"),
    RuleSpec(12, "normal", "rendah", "panas", "sedang"),
    RuleSpec(13, "normal", "sedang", "sejuk", "sedang"),
    RuleSpec(14, "normal", "sedang", "hangat", "sedang"),
    RuleSpec(15, "normal", "sedang", "panas", "cepat"),
    RuleSpec(16, "normal", "tinggi", "sejuk", "sedang"),
    RuleSpec(17, "normal", "tinggi", "hangat", "cepat"),
    RuleSpec(18, "normal", "tinggi", "panas", "cepat"),
    RuleSpec(19, "panas", "rendah", "sejuk", "sedang"),
    RuleSpec(20, "panas", "rendah", "hangat", "cepat"),
    RuleSpec(21, "panas", "rendah", "panas", "cepat"),
    RuleSpec(22, "panas", "sedang", "sejuk", "cepat"),
    RuleSpec(23, "panas", "sedang", "hangat", "cepat"),
    RuleSpec(24, "panas", "sedang", "panas", "cepat"),
    RuleSpec(25, "panas", "tinggi", "sejuk", "cepat"),
    RuleSpec(26, "panas", "tinggi", "hangat", "cepat"),
    RuleSpec(27, "panas", "tinggi", "panas", "cepat"),
)

# Koordinat parameter fungsi keanggotaan sesuai Bab IV Bagian 4.2.a
MF_PARAMS: dict[str, dict[str, tuple[str, list[float]]]] = {
    "cpu_temp": {
        "dingin": ("trapmf", [30.0, 30.0, 45.0, 55.0]),
        "normal": ("trimf", [45.0, 62.5, 80.0]),
        "panas": ("trapmf", [70.0, 82.0, 100.0, 100.0]),
    },
    "cpu_load": {
        "rendah": ("trapmf", [0.0, 0.0, 25.0, 45.0]),
        "sedang": ("trimf", [30.0, 55.0, 80.0]),
        "tinggi": ("trapmf", [65.0, 85.0, 100.0, 100.0]),
    },
    "room_temp": {
        "sejuk": ("trapmf", [18.0, 18.0, 22.0, 26.0]),
        "hangat": ("trimf", [23.0, 28.0, 33.0]),
        "panas": ("trapmf", [30.0, 34.0, 40.0, 40.0]),
    },
    "fan_speed": {
        "lambat": ("trapmf", [800.0, 800.0, 1100.0, 1550.0]),
        "sedang": ("trimf", [1350.0, 1900.0, 2450.0]),
        "cepat": ("trapmf", [2200.0, 2600.0, 3000.0, 3000.0]),
    },
}


def classify_fan_speed(rpm: float) -> str:
    """Menentukan kategori linguistik dominan dari nilai keluaran RPM."""
    universe = np.arange(800.0, 3001.0, 1.0)
    memberships = {}
    for label, (mf_type, params) in MF_PARAMS["fan_speed"].items():
        if mf_type == "trapmf":
            curve = fuzz.trapmf(universe, params)
        else:
            curve = fuzz.trimf(universe, params)
        memberships[label] = float(fuzz.interp_membership(universe, curve, rpm))
    return max(memberships, key=memberships.get).capitalize()


class SmartCoolingFuzzySystem:
    """Sistem Inferensi Fuzzy Mamdani untuk pengendalian kipas pendingin PC."""

    CPU_TEMP_RANGE = (30.0, 100.0)
    CPU_LOAD_RANGE = (0.0, 100.0)
    ROOM_TEMP_RANGE = (18.0, 40.0)
    FAN_SPEED_RANGE = (800.0, 3000.0)

    def __init__(self) -> None:
        self._build_variables()
        self._build_membership_functions()
        self._build_rules()
        self.control_system = ctrl.ControlSystem(self.rules)

    def _build_variables(self) -> None:
        """Mendefinisikan semesta pembicaraan variabel input dan output."""
        self.cpu_temp = ctrl.Antecedent(np.arange(30.0, 100.5, 0.5), "cpu_temp")
        self.cpu_load = ctrl.Antecedent(np.arange(0.0, 100.5, 0.5), "cpu_load")
        self.room_temp = ctrl.Antecedent(np.arange(18.0, 40.5, 0.5), "room_temp")
        self.fan_speed = ctrl.Consequent(
            np.arange(800.0, 3001.0, 1.0),
            "fan_speed",
            defuzzify_method="centroid",
        )

    def _build_membership_functions(self) -> None:
        """Membangun fungsi keanggotaan trapesium (trapmf) dan segitiga (trimf)."""
        var_map = {
            "cpu_temp": self.cpu_temp,
            "cpu_load": self.cpu_load,
            "room_temp": self.room_temp,
            "fan_speed": self.fan_speed,
        }
        for var_name, var_obj in var_map.items():
            for label, (mf_type, params) in MF_PARAMS[var_name].items():
                if mf_type == "trapmf":
                    var_obj[label] = fuzz.trapmf(var_obj.universe, params)
                elif mf_type == "trimf":
                    var_obj[label] = fuzz.trimf(var_obj.universe, params)
                else:
                    raise ValueError(f"Tipe fungsi keanggotaan tidak dikenali: {mf_type}")

    def _build_rules(self) -> None:
        """Menyusun 27 aturan linguistik IF-THEN (operator AND = MIN)."""
        self.rules: list[ctrl.Rule] = []
        for spec in RULE_DEFINITIONS:
            rule = ctrl.Rule(
                self.cpu_temp[spec.cpu_temp]
                & self.cpu_load[spec.cpu_load]
                & self.room_temp[spec.room_temp],
                self.fan_speed[spec.fan_speed],
                label=f"R{spec.rule_id}",
            )
            self.rules.append(rule)

    @classmethod
    def validate_inputs(
        cls,
        cpu_temp: float,
        cpu_load: float,
        room_temp: float,
    ) -> tuple[float, float, float]:
        """Memvalidasi agar input numerik berada dalam semesta pembicaraan."""
        ct = float(cpu_temp)
        cl = float(cpu_load)
        rt = float(room_temp)

        if not (cls.CPU_TEMP_RANGE[0] <= ct <= cls.CPU_TEMP_RANGE[1]):
            raise ValueError(
                f"cpu_temp ({ct}) harus berada pada rentang "
                f"{cls.CPU_TEMP_RANGE[0]}..{cls.CPU_TEMP_RANGE[1]} °C"
            )
        if not (cls.CPU_LOAD_RANGE[0] <= cl <= cls.CPU_LOAD_RANGE[1]):
            raise ValueError(
                f"cpu_load ({cl}) harus berada pada rentang "
                f"{cls.CPU_LOAD_RANGE[0]}..{cls.CPU_LOAD_RANGE[1]} %"
            )
        if not (cls.ROOM_TEMP_RANGE[0] <= rt <= cls.ROOM_TEMP_RANGE[1]):
            raise ValueError(
                f"room_temp ({rt}) harus berada pada rentang "
                f"{cls.ROOM_TEMP_RANGE[0]}..{cls.ROOM_TEMP_RANGE[1]} °C"
            )
        return ct, cl, rt

    def compute(self, cpu_temp: float, cpu_load: float, room_temp: float) -> float:
        """Menghitung kecepatan kipas (RPM) dari tiga input crisp menggunakan skfuzzy."""
        ct, cl, rt = self.validate_inputs(cpu_temp, cpu_load, room_temp)
        simulation = ctrl.ControlSystemSimulation(self.control_system)
        simulation.input["cpu_temp"] = ct
        simulation.input["cpu_load"] = cl
        simulation.input["room_temp"] = rt
        simulation.compute()
        return float(simulation.output["fan_speed"])

    def fuzzify(self, cpu_temp: float, cpu_load: float, room_temp: float) -> dict[str, dict[str, float]]:
        """Menghitung derajat keanggotaan crisp input pada seluruh himpunan fuzzy."""
        ct, cl, rt = self.validate_inputs(cpu_temp, cpu_load, room_temp)
        inputs = {"cpu_temp": ct, "cpu_load": cl, "room_temp": rt}
        var_objs = {
            "cpu_temp": self.cpu_temp,
            "cpu_load": self.cpu_load,
            "room_temp": self.room_temp,
        }

        degrees: dict[str, dict[str, float]] = {}
        for name, value in inputs.items():
            var_obj = var_objs[name]
            degrees[name] = {
                label: float(
                    fuzz.interp_membership(var_obj.universe, var_obj[label].mf, value)
                )
                for label in MF_PARAMS[name]
            }
        return degrees

    def explain_calculation(
        self,
        cpu_temp: float,
        cpu_load: float,
        room_temp: float,
    ) -> dict[str, Any]:
        """Menghasilkan rincian perhitungan Mamdani langkah demi langkah (untuk Bab IV 4.2.d).

        Meliputi:
        1. Fuzzifikasi (derajat keanggotaan tiap himpunan input)
        2. Inferensi MIN (alpha-predikat setiap aturan yang aktif > 0)
        3. Implikasi (clipping) dan Agregasi MAX
        4. Defuzzifikasi Centroid (COG) dan perbandingan dengan hasil skfuzzy
        """
        ct, cl, rt = self.validate_inputs(cpu_temp, cpu_load, room_temp)
        memberships = self.fuzzify(ct, cl, rt)

        active_rules: list[dict[str, Any]] = []
        max_alpha_by_output: dict[str, float] = {"lambat": 0.0, "sedang": 0.0, "cepat": 0.0}

        for spec in RULE_DEFINITIONS:
            mu_ct = memberships["cpu_temp"][spec.cpu_temp]
            mu_cl = memberships["cpu_load"][spec.cpu_load]
            mu_rt = memberships["room_temp"][spec.room_temp]
            alpha = min(mu_ct, mu_cl, mu_rt)
            if alpha > 0.0:
                active_rules.append(
                    {
                        "rule_id": spec.rule_id,
                        "rule_text": spec.to_text(),
                        "mu_cpu_temp": mu_ct,
                        "mu_cpu_load": mu_cl,
                        "mu_room_temp": mu_rt,
                        "alpha": alpha,
                        "consequent": spec.fan_speed,
                    }
                )
                if alpha > max_alpha_by_output[spec.fan_speed]:
                    max_alpha_by_output[spec.fan_speed] = alpha

        universe_y = self.fan_speed.universe
        clipped_curves: dict[str, np.ndarray] = {}
        aggregated = np.zeros_like(universe_y, dtype=float)
        for out_label, alpha_val in max_alpha_by_output.items():
            clipped = np.fmin(alpha_val, self.fan_speed[out_label].mf)
            clipped_curves[out_label] = clipped
            aggregated = np.fmax(aggregated, clipped)

        centroid_manual = float(fuzz.defuzz(universe_y, aggregated, "centroid"))
        skfuzzy_rpm = self.compute(ct, cl, rt)

        return {
            "inputs": {"cpu_temp": ct, "cpu_load": cl, "room_temp": rt},
            "fuzzification": memberships,
            "active_rules": active_rules,
            "aggregated_alpha": max_alpha_by_output,
            "universe_fan_speed": universe_y,
            "clipped_curves": clipped_curves,
            "aggregated_curve": aggregated,
            "centroid_rpm": centroid_manual,
            "skfuzzy_rpm": skfuzzy_rpm,
            "category": classify_fan_speed(skfuzzy_rpm),
        }
