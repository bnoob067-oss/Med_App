import tkinter as tk
from tkinter import messagebox, filedialog
import customtkinter as ctk
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from enum import Enum
import warnings
import os
from pathlib import Path
import json
import numpy as np
from math import exp, log
import re

warnings.filterwarnings('ignore')

# ========== НАСТРОЙКИ CUSTOMTKINTER С УЛУЧШЕННОЙ ГОЛУБОЙ ТЕМОЙ ==========
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

# Увеличенные размеры для лучшей читаемости
ctk.set_widget_scaling(1.1)
ctk.set_window_scaling(1.0)

# Создание улучшенной цветовой схемы
COLORS = {
    "primary": "#0D47A1",
    "primary_light": "#1565C0",
    "secondary": "#1976D2",
    "accent": "#42A5F5",
    "accent_light": "#90CAF9",
    "background": "#E8F4FD",
    "surface": "#FFFFFF",
    "surface_light": "#F5F9FF",
    "text": "#0D47A1",
    "text_secondary": "#546E7A",
    "success": "#2E7D32",
    "warning": "#F57C00",
    "danger": "#C62828",
    "info": "#0288D1",
    "border": "#BBDEFB"
}


# ========== 1. МОДЕЛИ ДАННЫХ ==========
class Gender(Enum):
    MALE = "male"
    FEMALE = "female"


@dataclass
class PatientData:
    """Все данные пациента"""
    full_name: str = ""
    city: str = ""
    age: int = 45
    weight_kg: float = 78.0
    height_cm: float = 170.0
    gender: Gender = Gender.MALE
    cigarettes_per_day: int = 0
    blood_pressure_sys: Optional[int] = None
    blood_pressure_dia: Optional[int] = None
    cholesterol_total: Optional[float] = None
    glucose: Optional[float] = None
    hemoglobin: Optional[float] = None
    leukocytes: Optional[float] = None
    alt: Optional[float] = None
    ast: Optional[float] = None
    creatinine: Optional[float] = None
    tsh: Optional[float] = None
    vitamin_d: Optional[float] = None
    smoking: bool = False
    alcohol_freq: str = "never"
    physical_activity: str = "low"
    sleep_hours: float = 7.0
    stress_level: int = 3
    symptoms: List[str] = field(default_factory=list)

    def __post_init__(self):
        self.bmi = self.weight_kg / ((self.height_cm / 100) ** 2)


# ========== 2. УЛУЧШЕННАЯ СИСТЕМА ОЦЕНКИ ЗДОРОВЬЯ ==========
class HealthAssessmentEngine:
    """
    Продвинутая система оценки здоровья с учётом:
    - Нелинейных эффектов
    - Взаимосвязей между факторами
    - Возрастной коррекции
    - Корреляций симптомов
    """
    
    # Возрастные коэффициенты для разных показателей
    AGE_COEFFICIENTS = {
        "blood_pressure": {
            20: 110, 30: 115, 40: 120, 50: 125, 60: 130, 70: 135, 80: 140
        },
        "glucose": {
            20: 5.0, 30: 5.1, 40: 5.2, 50: 5.3, 60: 5.4, 70: 5.5, 80: 5.6
        },
        "cholesterol": {
            20: 4.5, 30: 4.8, 40: 5.0, 50: 5.2, 60: 5.3, 70: 5.4, 80: 5.4
        }
    }
    
    # Веса категорий с нелинейными функциями
    CATEGORY_WEIGHTS = {
        "vital_signs": 0.20,
        "metabolic": 0.18,
        "lifestyle": 0.15,
        "mental": 0.12,
        "symptoms_severe": 0.20,
        "symptoms_mild": 0.15,
    }
    
    # Матрица корреляций симптомов
    SYMPTOM_CORRELATIONS = {
        ("fatigue", "sleep_apnea"): 0.45,
        ("fatigue", "insomnia"): 0.52,
        ("fatigue", "depressed_mood"): 0.61,
        ("chest_pain", "shortness_breath"): 0.68,
        ("chest_pain", "palpitations"): 0.55,
        ("headache", "dizziness"): 0.42,
        ("joint_pain", "morning_stiffness"): 0.73,
        ("anxiety", "insomnia"): 0.58,
        ("weight_gain", "fatigue"): 0.35,
        ("weight_loss", "fatigue"): 0.48,
        ("cough", "wheezing"): 0.72,
        ("nausea", "vomiting"): 0.65,
        ("abdominal_pain", "bloating"): 0.58,
    }
    
    def __init__(self):
        self.symptom_db = {
            "chest_pain": {"weight": 15.0, "category": "symptoms_severe", "is_critical": True},
            "shortness_breath": {"weight": 12.0, "category": "symptoms_severe", "is_critical": True},
            "suicidal_thoughts": {"weight": 25.0, "category": "symptoms_severe", "is_critical": True},
            "chest_tightness": {"weight": 10.0, "category": "symptoms_severe", "is_critical": True},
            "palpitations": {"weight": 8.0, "category": "symptoms_severe", "is_critical": False},
            "fever": {"weight": 8.0, "category": "symptoms_severe", "is_critical": False},
            "unexplained_bruising": {"weight": 7.0, "category": "symptoms_severe", "is_critical": False},
            "weight_loss": {"weight": 6.0, "category": "symptoms_mild", "is_critical": False},
            "vomiting": {"weight": 7.0, "category": "symptoms_severe", "is_critical": False},
            "diarrhea": {"weight": 5.0, "category": "symptoms_mild", "is_critical": False},
            "fatigue": {"weight": 5.0, "category": "symptoms_mild", "is_critical": False},
            "dizziness": {"weight": 6.0, "category": "symptoms_mild", "is_critical": False},
            "headache": {"weight": 4.0, "category": "symptoms_mild", "is_critical": False},
            "low_mood": {"weight": 7.0, "category": "symptoms_mild", "is_critical": False},
            "anxiety": {"weight": 6.0, "category": "symptoms_mild", "is_critical": False},
            "insomnia": {"weight": 5.0, "category": "symptoms_mild", "is_critical": False},
            "anhedonia": {"weight": 7.0, "category": "symptoms_mild", "is_critical": False},
            "hopelessness": {"weight": 8.0, "category": "symptoms_mild", "is_critical": False},
            "cough": {"weight": 3.0, "category": "symptoms_mild", "is_critical": False},
            "nausea": {"weight": 4.0, "category": "symptoms_mild", "is_critical": False},
            "joint_pain": {"weight": 5.0, "category": "symptoms_mild", "is_critical": False},
            "muscle_weakness": {"weight": 5.0, "category": "symptoms_mild", "is_critical": False},
            "back_pain": {"weight": 4.0, "category": "symptoms_mild", "is_critical": False},
            "abdominal_pain": {"weight": 6.0, "category": "symptoms_mild", "is_critical": False},
            "bloating": {"weight": 3.0, "category": "symptoms_mild", "is_critical": False},
            "heartburn": {"weight": 4.0, "category": "symptoms_mild", "is_critical": False},
            "constipation": {"weight": 3.0, "category": "symptoms_mild", "is_critical": False},
            "dry_skin": {"weight": 2.0, "category": "symptoms_mild", "is_critical": False},
            "hair_loss": {"weight": 3.0, "category": "symptoms_mild", "is_critical": False},
            "skin_rashes": {"weight": 3.0, "category": "symptoms_mild", "is_critical": False},
            "cold_hands": {"weight": 2.0, "category": "symptoms_mild", "is_critical": False},
            "brittle_nails": {"weight": 2.0, "category": "symptoms_mild", "is_critical": False},
            "tinnitus": {"weight": 3.0, "category": "symptoms_mild", "is_critical": False},
            "nosebleed": {"weight": 3.0, "category": "symptoms_mild", "is_critical": False},
            "sweating": {"weight": 3.0, "category": "symptoms_mild", "is_critical": False},
            "sleep_apnea": {"weight": 5.0, "category": "symptoms_mild", "is_critical": False},
            "social_withdrawal": {"weight": 5.0, "category": "symptoms_mild", "is_critical": False},
            "difficulty_concentrating": {"weight": 4.0, "category": "symptoms_mild", "is_critical": False},
            "polydipsia": {"weight": 6.0, "category": "symptoms_mild", "is_critical": False},
            "polyuria": {"weight": 6.0, "category": "symptoms_mild", "is_critical": False},
            "blurred_vision": {"weight": 7.0, "category": "symptoms_mild", "is_critical": False},
            "frequent_infections": {"weight": 5.0, "category": "symptoms_mild", "is_critical": False},
            "slow_healing": {"weight": 6.0, "category": "symptoms_mild", "is_critical": False},
            "numbness_hands_feet": {"weight": 6.0, "category": "symptoms_mild", "is_critical": False},
            "cold_intolerance": {"weight": 4.0, "category": "symptoms_mild", "is_critical": False},
            "morning_stiffness": {"weight": 5.0, "category": "symptoms_mild", "is_critical": False},
            "joint_swelling": {"weight": 6.0, "category": "symptoms_mild", "is_critical": False},
            "bone_pain": {"weight": 6.0, "category": "symptoms_mild", "is_critical": False},
            "limited_mobility": {"weight": 5.0, "category": "symptoms_mild", "is_critical": False},
            "loss_of_appetite": {"weight": 5.0, "category": "symptoms_mild", "is_critical": False},
            "xanthelasma": {"weight": 3.0, "category": "symptoms_mild", "is_critical": False},
            "nocturnal_cough": {"weight": 4.0, "category": "symptoms_mild", "is_critical": False},
            "wheezing": {"weight": 8.0, "category": "symptoms_severe", "is_critical": False},
            "pale_skin": {"weight": 5.0, "category": "symptoms_mild", "is_critical": False},
            "weight_gain": {"weight": 5.0, "category": "symptoms_mild", "is_critical": False},
        }
        
        self.lab_baseline = {
            "glucose": 5.2,
            "cholesterol": 5.0,
            "hemoglobin_male": 150,
            "hemoglobin_female": 135,
            "alt": 25,
            "tsh": 2.0,
            "vitamin_d": 35,
            "bp_sys": 120,
            "bp_dia": 80,
        }
    
    def get_age_adjusted_target(self, param: str, age: int, gender: Gender) -> float:
        """Получение возрастной нормы для параметра"""
        if param in self.AGE_COEFFICIENTS:
            ages = sorted(self.AGE_COEFFICIENTS[param].keys())
            for i, a in enumerate(ages):
                if age <= a:
                    if i == 0:
                        return self.AGE_COEFFICIENTS[param][a]
                    prev_a = ages[i-1]
                    prev_val = self.AGE_COEFFICIENTS[param][prev_a]
                    curr_val = self.AGE_COEFFICIENTS[param][a]
                    ratio = (age - prev_a) / (a - prev_a)
                    return prev_val + ratio * (curr_val - prev_val)
            return self.AGE_COEFFICIENTS[param][ages[-1]]
        
        if param == "hemoglobin":
            baseline = 150 if gender == Gender.MALE else 135
            if age > 70:
                baseline -= 5
            elif age > 50:
                baseline -= 2
            return baseline
        
        return self.lab_baseline.get(param, 0)
    
    def calculate_lab_deviation_penalty(self, patient: PatientData) -> float:
        """Расчёт штрафа за отклонение лабораторных показателей"""
        penalty = 0.0
        
        if patient.glucose:
            target = self.get_age_adjusted_target("glucose", patient.age, patient.gender)
            deviation = (patient.glucose - target) / target
            if deviation > 0:
                penalty += 15.0 * (exp(deviation * 2) - 1) if deviation > 0.1 else 5.0 * deviation * 2
        
        if patient.cholesterol_total:
            target = self.get_age_adjusted_target("cholesterol", patient.age, patient.gender)
            deviation = (patient.cholesterol_total - target) / target
            if deviation > 0:
                penalty += 12.0 * (exp(deviation) - 1)
        
        if patient.hemoglobin:
            target = self.get_age_adjusted_target("hemoglobin", patient.age, patient.gender)
            deviation = (target - patient.hemoglobin) / target
            if deviation > 0:
                penalty += 20.0 * deviation ** 1.5
        
        if patient.blood_pressure_sys:
            target = self.get_age_adjusted_target("bp_sys", patient.age, patient.gender)
            deviation = (patient.blood_pressure_sys - target) / target
            if deviation > 0:
                penalty += 18.0 * (exp(deviation * 1.5) - 1)
        
        if patient.tsh:
            if patient.tsh > 4.0:
                penalty += 10.0 * log(patient.tsh / 3.0) if patient.tsh > 3 else 5.0
            elif patient.tsh < 0.4:
                penalty += 10.0 * (0.4 - patient.tsh) / 0.4
        
        if patient.vitamin_d:
            if patient.vitamin_d < 20:
                penalty += 15.0 * (1 - patient.vitamin_d / 20) ** 1.5
            elif patient.vitamin_d < 30:
                penalty += 5.0 * (1 - patient.vitamin_d / 30)
        
        return min(penalty, 50.0)
    
    def calculate_symptom_penalty_with_correlations(self, symptoms: List[str]) -> Tuple[float, Dict]:
        """Расчёт штрафа за симптомы с учётом корреляций"""
        if not symptoms:
            return 0.0, {"severe": 0, "mild": 0, "critical": 0}
        
        category_scores = {"symptoms_severe": 0.0, "symptoms_mild": 0.0}
        severity_counts = {"critical": 0, "severe": 0, "mild": 0}
        
        for symptom in symptoms:
            info = self.symptom_db.get(symptom, {"weight": 3.0, "category": "symptoms_mild", "is_critical": False})
            weight = info["weight"]
            category = info["category"]
            
            category_scores[category] += weight
            
            if info.get("is_critical", False):
                severity_counts["critical"] += 1
            elif weight >= 6.0:
                severity_counts["severe"] += 1
            else:
                severity_counts["mild"] += 1
        
        correlation_penalty = 0.0
        symptom_set = set(symptoms)
        
        for (s1, s2), corr in self.SYMPTOM_CORRELATIONS.items():
            if s1 in symptom_set and s2 in symptom_set:
                correlation_penalty -= 2.0 * corr
        
        n_symptoms = len(symptoms)
        if n_symptoms > 5:
            multiplier = 1 + 0.1 * (n_symptoms - 5)
        elif n_symptoms > 10:
            multiplier = 1 + 0.05 * (n_symptoms - 10) + 0.5
        else:
            multiplier = 1.0
        
        total_penalty = (category_scores["symptoms_severe"] * 1.2 + category_scores["symptoms_mild"]) * multiplier
        total_penalty += correlation_penalty
        total_penalty = min(max(total_penalty, 0), 70.0)
        
        return total_penalty, severity_counts
    
    def calculate_lifestyle_penalty(self, patient: PatientData) -> float:
        """Расчёт штрафа за образ жизни"""
        penalty = 0.0
        
        if patient.smoking and patient.cigarettes_per_day > 0:
            cigs = min(patient.cigarettes_per_day, 40)
            if cigs <= 5:
                penalty += 8.0
            elif cigs <= 10:
                penalty += 12.0
            elif cigs <= 20:
                penalty += 18.0
            else:
                penalty += 25.0 + (cigs - 20) * 0.5
        
        bmi = patient.bmi
        if bmi > 40:
            penalty += 22.0
        elif bmi > 35:
            penalty += 16.0
        elif bmi > 30:
            penalty += 10.0
        elif bmi > 27:
            penalty += 5.0
        elif bmi < 18.5:
            penalty += 8.0
        
        alcohol_penalties = {
            "never": 0,
            "rarely": 2.0,
            "weekly": 5.0,
            "daily": 12.0
        }
        penalty += alcohol_penalties.get(patient.alcohol_freq, 0)
        
        activity_benefits = {
            "high": -8.0,
            "moderate": -3.0,
            "low": 5.0
        }
        penalty += activity_benefits.get(patient.physical_activity, 0)
        
        sleep = patient.sleep_hours
        if sleep < 5:
            penalty += 12.0
        elif sleep < 6:
            penalty += 7.0
        elif sleep < 7:
            penalty += 3.0
        elif sleep > 9:
            penalty += 5.0
        elif sleep > 10:
            penalty += 10.0
        
        stress = patient.stress_level
        if stress > 90:
            penalty += 20.0
        elif stress > 70:
            penalty += 12.0
        elif stress > 50:
            penalty += 7.0
        elif stress > 30:
            penalty += 3.0
        
        return penalty
    
    def assess_health(self, patient: PatientData, diagnoses: List[Dict]) -> Dict:
        """Комплексная оценка здоровья"""
        lab_penalty = self.calculate_lab_deviation_penalty(patient)
        symptom_penalty, symptom_counts = self.calculate_symptom_penalty_with_correlations(patient.symptoms)
        lifestyle_penalty = self.calculate_lifestyle_penalty(patient)
        
        disease_penalty = 0.0
        diseases_high_risk = []
        diseases_medium_risk = []
        
        for diag in diagnoses:
            prob = diag["probability"]
            if prob > 0.5:
                disease_penalty += 18.0
                diseases_high_risk.append(diag["disease"])
            elif prob > 0.3:
                disease_penalty += 8.0
                diseases_medium_risk.append(diag["disease"])
            elif prob > 0.15:
                disease_penalty += 3.0
        
        age_factor = 1.0
        if patient.age > 70:
            age_factor = 0.85
        elif patient.age > 60:
            age_factor = 0.90
        elif patient.age > 50:
            age_factor = 0.95
        
        total_penalty = (
            lab_penalty * self.CATEGORY_WEIGHTS["vital_signs"] * 2 +
            symptom_penalty * (self.CATEGORY_WEIGHTS["symptoms_severe"] + self.CATEGORY_WEIGHTS["symptoms_mild"]) +
            lifestyle_penalty * self.CATEGORY_WEIGHTS["lifestyle"] +
            disease_penalty * self.CATEGORY_WEIGHTS["metabolic"]
        ) * age_factor
        
        bonus = 0.0
        
        if patient.physical_activity == "high":
            bonus += 5.0
        elif patient.physical_activity == "moderate":
            bonus += 2.0
        
        if 7 <= patient.sleep_hours <= 8:
            bonus += 3.0
        
        if patient.stress_level < 30:
            bonus += 4.0
        elif patient.stress_level < 20:
            bonus += 7.0
        
        if not patient.smoking and patient.alcohol_freq in ["never", "rarely"]:
            bonus += 5.0
        
        score = 100 - total_penalty + bonus
        score = max(0, min(100, score))
        
        breakdown = {
            "lab_penalty": round(lab_penalty, 1),
            "symptom_penalty": round(symptom_penalty, 1),
            "lifestyle_penalty": round(lifestyle_penalty, 1),
            "disease_penalty": round(disease_penalty, 1),
            "bonus": round(bonus, 1),
            "age_factor": age_factor,
            "symptom_counts": symptom_counts,
            "diseases_high_risk": diseases_high_risk,
            "diseases_medium_risk": diseases_medium_risk,
            "lab_explanation": "Проблемы с показателями крови" if lab_penalty > 5 else "Показатели крови в норме",
            "symptom_explanation": "Беспокоящие симптомы" if symptom_penalty > 5 else "Выраженных симптомов нет",
            "lifestyle_explanation": "Образ жизни требует внимания" if lifestyle_penalty > 5 else "Образ жизни хороший",
            "bonus_explanation": "Бонус за здоровые привычки" if bonus > 0 else "Нет бонусных баллов"
        }
        
        if score >= 85:
            grade = "Отличное здоровье"
            color = "#2E7D32"
            icon = "🌟"
            recommendation = "Поддерживайте текущий образ жизни. Регулярные профилактические осмотры."
        elif score >= 70:
            grade = "Хорошее здоровье, есть незначительные отклонения"
            color = "#1565C0"
            icon = "👍"
            recommendation = "Обратите внимание на выявленные факторы риска. Рекомендуется коррекция образа жизни."
        elif score >= 50:
            grade = "Удовлетворительное здоровье, требуется коррекция"
            color = "#F57C00"
            icon = "⚠️"
            recommendation = "Рекомендуется консультация врача по выявленным отклонениям. Необходимо изменить образ жизни."
        elif score >= 30:
            grade = "Неудовлетворительное здоровье, требуется обследование"
            color = "#E65100"
            icon = "⚠️⚠️"
            recommendation = "Настоятельно рекомендуется комплексное медицинское обследование. Требуется коррекция лечения."
        else:
            grade = "Критическое состояние, срочное медицинское вмешательство"
            color = "#C62828"
            icon = "🚨🚨🚨"
            recommendation = "НЕМЕДЛЕННО ОБРАТИТЕСЬ К ВРАЧУ! Возможны серьёзные заболевания."
        
        return {
            'score': score,
            'grade': grade,
            'color': color,
            'icon': icon,
            'recommendation': recommendation,
            'breakdown': breakdown
        }


# ========== 3. ДИАГНОСТИЧЕСКАЯ СИСТЕМА ==========
class EnhancedBayesianDiagnosticSystem:
    """Улучшенная диагностическая система"""
    
    def __init__(self):
        self.base_rates = {
            "diabetes": 0.086,
            "hypertension": 0.412,
            "anemia": 0.057,
            "obesity": 0.325,
            "depression": 0.082,
            "hypothyroidism": 0.047,
            "vitamin_d_deficiency": 0.428,
            "hyperlipidemia": 0.589,
            "asthma": 0.06,
            "arthritis": 0.15,
            "gastritis": 0.20
        }
        
        self.symptom_probabilities = {
            "diabetes": {
                "polydipsia": 0.78, "polyuria": 0.72, "fatigue": 0.63,
                "weight_loss": 0.52, "blurred_vision": 0.43, "frequent_infections": 0.45,
                "slow_healing": 0.48, "numbness_hands_feet": 0.41
            },
            "hypertension": {
                "headache": 0.53, "dizziness": 0.48, "tinnitus": 0.32,
                "nosebleed": 0.27, "fatigue": 0.42, "chest_pain": 0.35,
                "palpitations": 0.38
            },
            "anemia": {
                "fatigue": 0.87, "pale_skin": 0.72, "dizziness": 0.58,
                "cold_hands": 0.53, "shortness_breath": 0.48, "headache": 0.42,
                "brittle_nails": 0.39, "hair_loss": 0.35
            },
            "obesity": {
                "fatigue": 0.54, "joint_pain": 0.48, "shortness_breath": 0.43,
                "sweating": 0.38, "sleep_apnea": 0.33, "back_pain": 0.35,
                "skin_rashes": 0.28
            },
            "depression": {
                "low_mood": 0.96, "anhedonia": 0.91, "insomnia": 0.73,
                "fatigue": 0.83, "appetite_change": 0.68, "anxiety": 0.77,
                "hopelessness": 0.72, "suicidal_thoughts": 0.28, "social_withdrawal": 0.69,
                "difficulty_concentrating": 0.74
            },
            "hypothyroidism": {
                "fatigue": 0.84, "weight_gain": 0.73, "cold_intolerance": 0.68,
                "dry_skin": 0.63, "constipation": 0.54, "depressed_mood": 0.58,
                "hair_loss": 0.51, "muscle_weakness": 0.47
            },
            "vitamin_d_deficiency": {
                "fatigue": 0.74, "bone_pain": 0.68, "muscle_weakness": 0.63,
                "joint_pain": 0.54, "depressed_mood": 0.48, "hair_loss": 0.41,
                "frequent_infections": 0.44
            },
            "hyperlipidemia": {
                "asymptomatic": 0.72, "chest_pain": 0.28, "fatigue": 0.38,
                "xanthelasma": 0.22
            },
            "asthma": {
                "wheezing": 0.85, "shortness_breath": 0.82, "chest_tightness": 0.75,
                "cough": 0.70, "nocturnal_cough": 0.65
            },
            "arthritis": {
                "joint_pain": 0.88, "morning_stiffness": 0.82, "joint_swelling": 0.71,
                "limited_mobility": 0.68
            },
            "gastritis": {
                "abdominal_pain": 0.84, "nausea": 0.71, "bloating": 0.68,
                "heartburn": 0.73, "loss_of_appetite": 0.59
            }
        }
        
        self.lab_references = {
            "glucose": {"mean": 5.2, "std": 0.8, "critical_high": 7.0},
            "cholesterol": {"mean": 5.0, "std": 1.0, "critical_high": 6.2},
            "hemoglobin_male": {"mean": 150, "std": 15, "critical_low": 130},
            "hemoglobin_female": {"mean": 135, "std": 12, "critical_low": 120},
            "alt": {"mean": 25, "std": 15, "critical_high": 40},
            "tsh": {"mean": 2.0, "std": 1.0, "critical_high": 4.0},
            "vitamin_d": {"mean": 35, "std": 15, "critical_low": 20}
        }
        
        self.risk_weights = {
            "diabetes": {"age_45": 0.32, "bmi_30": 0.41, "glucose_6.1": 0.78},
            "hypertension": {"age_60": 0.38, "bmi_28": 0.33, "smoking": 0.44},
            "heart_disease": {"age_50": 0.52, "smoking": 0.68, "hypertension": 0.73}
        }
        
        self.health_engine = HealthAssessmentEngine()
    
    def calculate_posterior_probability(self, patient: PatientData, disease: str) -> float:
        prior = self.base_rates.get(disease, 0.01)
        symptoms_likelihood = self._calculate_symptoms_likelihood(patient, disease)
        lab_adjustment = self._calculate_lab_adjustment(patient, disease)
        risk_adjustment = self._calculate_risk_adjustment(patient, disease)
        posterior = prior * symptoms_likelihood * lab_adjustment * risk_adjustment
        return min(max(posterior, 0.005), 0.99)
    
    def _calculate_symptoms_likelihood(self, patient: PatientData, disease: str) -> float:
        disease_symptoms = self.symptom_probabilities.get(disease, {})
        present_symptoms = set(patient.symptoms)
        
        if not present_symptoms:
            return 0.1
        
        likelihood = 1.0
        for symptom in present_symptoms:
            if symptom in disease_symptoms:
                likelihood *= disease_symptoms[symptom]
            else:
                likelihood *= 0.08
        
        return min(likelihood, 0.95)
    
    def _calculate_lab_adjustment(self, patient: PatientData, disease: str) -> float:
        adjustment = 1.0
        
        if disease == "diabetes" and patient.glucose:
            if patient.glucose >= 7.0:
                adjustment *= 3.0
            elif patient.glucose >= 6.1:
                adjustment *= 1.8
                
        if disease == "hypertension" and patient.blood_pressure_sys:
            if patient.blood_pressure_sys >= 160:
                adjustment *= 2.5
            elif patient.blood_pressure_sys >= 140:
                adjustment *= 1.8
        
        if disease == "anemia" and patient.hemoglobin:
            threshold = 130 if patient.gender == Gender.MALE else 120
            if patient.hemoglobin < threshold:
                adjustment *= (threshold - patient.hemoglobin) / threshold * 2 + 1
        
        if disease == "hypothyroidism" and patient.tsh and patient.tsh > 4.0:
            adjustment *= min(patient.tsh / 4.0, 3.0)
        
        if disease == "vitamin_d_deficiency" and patient.vitamin_d and patient.vitamin_d < 20:
            adjustment *= (20 - patient.vitamin_d) / 20 * 2 + 1
        
        if disease == "hyperlipidemia" and patient.cholesterol_total and patient.cholesterol_total > 6.2:
            adjustment *= patient.cholesterol_total / 5.0
        
        return min(adjustment, 5.0)
    
    def _calculate_risk_adjustment(self, patient: PatientData, disease: str) -> float:
        weights = self.risk_weights.get(disease, {})
        if not weights:
            return 1.0
        
        total_weight = 0.0
        applied_weight = 0.0
        
        for factor, weight in weights.items():
            total_weight += weight
            
            if factor == "age_45" and patient.age >= 45:
                applied_weight += weight
            elif factor == "age_50" and patient.age >= 50:
                applied_weight += weight
            elif factor == "age_60" and patient.age >= 60:
                applied_weight += weight
            elif factor == "bmi_30" and patient.bmi >= 30:
                applied_weight += weight
            elif factor == "bmi_28" and patient.bmi >= 28:
                applied_weight += weight
            elif factor == "glucose_6.1" and patient.glucose and patient.glucose >= 6.1:
                applied_weight += weight
            elif factor == "smoking" and patient.smoking:
                applied_weight += weight
            elif factor == "hypertension" and patient.blood_pressure_sys and patient.blood_pressure_sys >= 140:
                applied_weight += weight
        
        if total_weight > 0:
            risk_score = applied_weight / total_weight
            return 1 + risk_score * 1.5
        return 1.0
    
    def diagnose(self, patient: PatientData) -> Dict:
        results = []
        diseases = ["diabetes", "hypertension", "anemia", "obesity", 
                   "depression", "hypothyroidism", "vitamin_d_deficiency", 
                   "hyperlipidemia", "asthma", "arthritis", "gastritis"]
        
        for disease in diseases:
            probability = self.calculate_posterior_probability(patient, disease)
            if probability > 0.12:
                results.append({
                    "disease": self._get_disease_name(disease),
                    "disease_key": disease,
                    "probability": probability,
                    "risk_level": int(probability * 100),
                    "confidence": self._get_confidence_level(probability)
                })
        
        results.sort(key=lambda x: x["probability"], reverse=True)
        treatment_plan = self._generate_treatment_plan(patient, results)
        health_assessment = self.health_engine.assess_health(patient, results)
        
        return {
            'diagnoses': results[:5],
            'treatment_plan': treatment_plan,
            'general_health': health_assessment,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    
    def _get_confidence_level(self, probability: float) -> str:
        if probability > 0.5:
            return "Высокий"
        elif probability > 0.3:
            return "Средний"
        else:
            return "Низкий"
    
    def _get_disease_name(self, disease_key: str) -> str:
        names = {
            "diabetes": "Сахарный диабет 2 типа",
            "hypertension": "Гипертоническая болезнь",
            "anemia": "Железодефицитная анемия",
            "obesity": "Ожирение",
            "depression": "Депрессивное расстройство",
            "hypothyroidism": "Гипотиреоз",
            "vitamin_d_deficiency": "Дефицит витамина D",
            "hyperlipidemia": "Гиперлипидемия",
            "asthma": "Бронхиальная астма",
            "arthritis": "Артрит/артроз",
            "gastritis": "Гастрит"
        }
        return names.get(disease_key, disease_key)
    
    def _generate_treatment_plan(self, patient: PatientData, diagnoses: List[Dict]) -> Dict:
        plan = {
            "medications": [],
            "lifestyle": [],
            "nutrition": [],
            "recommendations": [],
            "follow_up": []
        }
        
        for diag in diagnoses:
            disease = diag["disease_key"]
            prob = diag["probability"]
            
            if disease == "diabetes":
                if prob > 0.5:
                    plan["medications"].append("Метформин 1000-2000 мг/сут")
                plan["lifestyle"].extend(["Физическая активность 150-300 мин/неделю", "Контроль глюкозы"])
                plan["nutrition"].extend(["Диета с низким гликемическим индексом", "Ограничение углеводов"])
                
            elif disease == "hypertension":
                if prob > 0.5:
                    plan["medications"].append("Ингибиторы АПФ или блокаторы кальциевых каналов")
                plan["lifestyle"].extend(["Ограничение соли <5 г/день", "Контроль АД", "Отказ от курения"])
                plan["nutrition"].append("DASH-диета")
                
            elif disease == "anemia":
                plan["medications"].append("Препараты железа 100-200 мг/сут")
                plan["nutrition"].extend(["Красное мясо, печень, гречка", "Витамин С"])
                
            elif disease == "obesity":
                target_weight = patient.weight_kg * 0.85
                plan["lifestyle"].extend([f"Цель: снижение веса до {target_weight:.0f} кг", "Дефицит калорий 500-750 ккал/день"])
                
            elif disease == "depression":
                plan["medications"].append("Антидепрессанты по назначению психиатра")
                plan["lifestyle"].extend(["Физическая активность", "Режим сна", "Психотерапия"])
                plan["recommendations"].append("Обратиться к психиатру")
                
            elif disease == "hypothyroidism":
                plan["medications"].append("Левотироксин натрия")
                plan["follow_up"].append("Контроль ТТГ каждые 6-8 недель")
                
            elif disease == "vitamin_d_deficiency":
                plan["medications"].append("Витамин D 3000-5000 МЕ/сут")
                plan["nutrition"].append("Жирная рыба, яйца, молочные продукты")
                
            elif disease == "hyperlipidemia":
                if patient.cholesterol_total and patient.cholesterol_total > 6.2:
                    plan["medications"].append("Статины по назначению кардиолога")
                plan["nutrition"].append("Ограничение насыщенных жиров, увеличение омега-3")
                plan["lifestyle"].append("Физическая активность, снижение веса")
            
            elif disease == "asthma":
                plan["medications"].append("Ингаляционные кортикостероиды и бронходилататоры")
                plan["lifestyle"].append("Избегать триггеров (аллергены, холодный воздух)")
                plan["recommendations"].append("Консультация пульмонолога")
            
            elif disease == "arthritis":
                plan["medications"].append("НПВС, хондропротекторы")
                plan["lifestyle"].extend(["Лечебная физкультура", "Снижение нагрузки на суставы"])
                plan["recommendations"].append("Консультация ревматолога")
            
            elif disease == "gastritis":
                plan["medications"].append("Ингибиторы протонной помпы, антациды")
                plan["nutrition"].append("Диета №1: исключить острое, жареное, кислое")
                plan["lifestyle"].append("Регулярное питание малыми порциями")
        
        for key in plan:
            plan[key] = list(set(plan[key]))
        
        return plan


# ========== 4. ГЛАВНОЕ ПРИЛОЖЕНИЕ ==========
class MedicalDiagnosisApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.configure(fg_color=COLORS["background"])
        
        # Крупные шрифты
        self.title_font = ctk.CTkFont(size=28, weight="bold")
        self.section_font = ctk.CTkFont(size=24, weight="bold")
        self.label_font = ctk.CTkFont(size=20)
        self.entry_font = ctk.CTkFont(size=18)
        self.button_font = ctk.CTkFont(size=20, weight="bold")
        self.checkbox_font = ctk.CTkFont(size=18)
        self.tab_font = ctk.CTkFont(size=22, weight="bold")
        
        self.title("🏥 Медицинская Диагностическая Система - Diagnostics Pro Enhanced v3.0")
        
        self.is_fullscreen = True
        self.attributes('-fullscreen', True)
        self.bind('<Escape>', self.toggle_fullscreen)
        
        self.diagnostic_system = EnhancedBayesianDiagnosticSystem()
        
        self.vars = {}
        self.symptom_vars = {}
        
        self.init_symptoms()
        
        # СНАЧАЛА создаём все переменные
        self.init_variables()
        
        # ПОТОМ настраиваем валидаторы
        self.setup_input_validators()
        
        # ПОТОМ создаём виджеты
        self.create_widgets()
        self.setup_conflicting_symptoms()
        self.setup_smoking_dependency()
    
    def init_variables(self):
        """Создание всех переменных до настройки валидаторов"""
        # Основные переменные
        self.vars['full_name'] = ctk.StringVar(value="")
        self.vars['city'] = ctk.StringVar(value="")
        self.vars['gender'] = ctk.StringVar(value="male")
        self.vars['age'] = ctk.IntVar(value=45)
        self.vars['weight'] = ctk.DoubleVar(value=78.0)
        self.vars['height'] = ctk.DoubleVar(value=170.0)
        
        # Образ жизни
        self.vars['smoking'] = ctk.BooleanVar(value=False)
        self.vars['cigarettes'] = ctk.IntVar(value=0)
        self.vars['alcohol'] = ctk.StringVar(value="никогда")
        self.vars['activity'] = ctk.StringVar(value="умеренная (прогулки, зарядка)")
        self.vars['sleep_hours'] = ctk.IntVar(value=7)
        self.vars['sleep_minutes'] = ctk.IntVar(value=0)
        self.vars['sleep_total'] = ctk.DoubleVar(value=7.0)
        self.vars['stress'] = ctk.IntVar(value=30)
        
        # Лабораторные показатели
        self.vars['bp_sys'] = ctk.IntVar(value=120)
        self.vars['bp_dia'] = ctk.IntVar(value=80)
        self.vars['glucose'] = ctk.DoubleVar(value=5.5)
        self.vars['cholesterol'] = ctk.DoubleVar(value=5.0)
        self.vars['hemoglobin'] = ctk.IntVar(value=140)
        self.vars['alt'] = ctk.IntVar(value=25)
        self.vars['ast'] = ctk.IntVar(value=25)
        self.vars['tsh'] = ctk.DoubleVar(value=2.0)
        self.vars['vitamin_d'] = ctk.IntVar(value=30)
    
    def validate_numbers_only(self, text, allow_decimal=False):
        """Валидация: только цифры (и точка для дробных)"""
        if text == "":
            return True
        if allow_decimal:
            if re.match(r'^\d*\.?\d*$', text):
                if text.count('.') <= 1:
                    return True
        else:
            if re.match(r'^\d*$', text):
                return True
        return False
    
    def validate_text_only(self, text):
        """Валидация: только буквы, пробелы, дефисы (без цифр)"""
        if text == "":
            return True
        if re.match(r'^[а-яА-Яa-zA-Z\s\-]+$', text):
            return True
        return False
    
    def setup_input_validators(self):
        """Установка валидаторов для полей ввода"""
        # Регистрируем функции валидации
        vcmd_int = (self.register(self.validate_int_input), '%P')
        vcmd_float = (self.register(self.validate_float_input), '%P')
        
        # Сохраняем команды для использования в полях
        self.vcmd_int = vcmd_int
        self.vcmd_float = vcmd_float
        
        # Валидатор для возраста (макс 122)
        def validate_age(*args):
            try:
                val = self.vars['age'].get()
                if val > 122:
                    self.vars['age'].set(122)
                    messagebox.showwarning("Предупреждение", "Возраст не может превышать 122 лет")
            except:
                pass
        
        self.vars['age'].trace_add('write', validate_age)
        
        # Валидатор для веса (макс 610)
        def validate_weight(*args):
            try:
                val = self.vars['weight'].get()
                if val > 610:
                    self.vars['weight'].set(610)
                    messagebox.showwarning("Предупреждение", "Вес не может превышать 610 кг")
            except:
                pass
        
        self.vars['weight'].trace_add('write', validate_weight)
        
        # Валидатор для роста (макс 272)
        def validate_height(*args):
            try:
                val = self.vars['height'].get()
                if val > 272:
                    self.vars['height'].set(272)
                    messagebox.showwarning("Предупреждение", "Рост не может превышать 272 см")
            except:
                pass
        
        self.vars['height'].trace_add('write', validate_height)
        
        # Валидатор для сигарет (макс 40)
        def validate_cigarettes(*args):
            try:
                val = self.vars['cigarettes'].get()
                if val > 40:
                    self.vars['cigarettes'].set(40)
                    messagebox.showwarning("Предупреждение", "Максимальное количество сигарет в день - 40")
            except:
                pass
        
        self.vars['cigarettes'].trace_add('write', validate_cigarettes)
    
    def validate_int_input(self, value):
        """Валидатор для целочисленных полей"""
        if value == "":
            return True
        if value == "-":
            return True
        try:
            int(value)
            return True
        except ValueError:
            return False
    
    def validate_float_input(self, value):
        """Валидатор для дробных полей (цифры и точка)"""
        if value == "":
            return True
        if value == "-":
            return True
        if value == ".":
            return True
        try:
            float(value)
            if re.search(r'[a-zA-Zа-яА-Я]', value):
                return False
            return True
        except ValueError:
            return False
    
    def on_name_entry_change(self, *args):
        """Обработчик изменения поля ФИО - только буквы"""
        value = self.vars['full_name'].get()
        if value and not self.validate_text_only(value):
            if hasattr(self, '_last_valid_name'):
                self.vars['full_name'].set(self._last_valid_name)
            else:
                self.vars['full_name'].set("")
        else:
            self._last_valid_name = value
    
    def on_city_entry_change(self, *args):
        """Обработчик изменения поля Город - только буквы"""
        value = self.vars['city'].get()
        if value and not self.validate_text_only(value):
            if hasattr(self, '_last_valid_city'):
                self.vars['city'].set(self._last_valid_city)
            else:
                self.vars['city'].set("")
        else:
            self._last_valid_city = value
    
    def toggle_fullscreen(self, event=None):
        self.is_fullscreen = not self.is_fullscreen
        self.attributes('-fullscreen', self.is_fullscreen)
        
        if hasattr(self, 'mode_toggle_btn'):
            if self.is_fullscreen:
                self.mode_toggle_btn.configure(text="📟 Оконный режим")
            else:
                self.mode_toggle_btn.configure(text="🖥 Полноэкранный режим")
        
        if not self.is_fullscreen:
            self.geometry("1600x1000")
            self.minsize(1400, 800)
    
    def setup_smoking_dependency(self):
        """Настройка зависимости: поле сигарет активно только если выбран чекбокс курения"""
        def on_smoking_change(*args):
            if hasattr(self, 'cigarettes_entry') and self.cigarettes_entry.winfo_exists():
                if self.vars['smoking'].get():
                    self.cigarettes_entry.configure(state="normal")
                    self.cigarettes_entry.configure(placeholder_text="Введите количество (до 40)")
                else:
                    self.cigarettes_entry.configure(state="disabled")
                    self.cigarettes_entry.configure(placeholder_text="Включите 'Курение' для ввода")
                    self.vars['cigarettes'].set(0)
        
        self.vars['smoking'].trace_add('write', on_smoking_change)
        
        if hasattr(self, 'cigarettes_entry') and self.cigarettes_entry.winfo_exists():
            if self.vars['smoking'].get():
                self.cigarettes_entry.configure(state="normal")
            else:
                self.cigarettes_entry.configure(state="disabled")
    
    def init_symptoms(self):
        self.symptom_labels = {
            "fatigue": "Хроническая усталость/слабость",
            "fever": "Лихорадка/повышенная температура",
            "weight_loss": "Потеря веса (без диеты)",
            "weight_gain": "Набор веса",
            "night_sweats": "Ночная потливость",
            "unexplained_bruising": "Необъяснимые синяки",
            "polydipsia": "Постоянная сильная жажда",
            "polyuria": "Частое обильное мочеиспускание",
            "blurred_vision": "Затуманивание зрения",
            "frequent_infections": "Частые инфекции",
            "slow_healing": "Медленное заживление ран",
            "numbness_hands_feet": "Онемение рук/ног",
            "headache": "Головные боли (частые)",
            "dizziness": "Головокружение",
            "chest_pain": "Боли в груди/давящие боли",
            "palpitations": "Сердцебиение",
            "shortness_breath": "Одышка при нагрузке",
            "chest_tightness": "Стеснение в груди",
            "tinnitus": "Шум в ушах",
            "nosebleed": "Носовые кровотечения",
            "cough": "Кашель",
            "wheezing": "Свистящее дыхание/хрипы",
            "nocturnal_cough": "Ночной кашель",
            "pale_skin": "Бледность кожи",
            "cold_hands": "Холодные кисти и стопы",
            "brittle_nails": "Ломкие ногти",
            "joint_pain": "Боли в суставах",
            "morning_stiffness": "Скованность суставов (особенно утром)",
            "joint_swelling": "Опухание суставов",
            "bone_pain": "Боли в костях",
            "muscle_weakness": "Мышечная слабость",
            "back_pain": "Боли в спине",
            "limited_mobility": "Ограничение подвижности",
            "low_mood": "Подавленное настроение",
            "anhedonia": "Потеря интереса к жизни",
            "insomnia": "Бессонница",
            "anxiety": "Тревожность",
            "hopelessness": "Чувство безнадежности",
            "suicidal_thoughts": "Мысли о смерти/самоубийстве",
            "social_withdrawal": "Социальная изоляция",
            "difficulty_concentrating": "Трудности с концентрацией",
            "cold_intolerance": "Непереносимость холода",
            "constipation": "Запоры",
            "dry_skin": "Сухость кожи",
            "hair_loss": "Выпадение волос",
            "abdominal_pain": "Боли в животе",
            "nausea": "Тошнота",
            "vomiting": "Рвота",
            "diarrhea": "Диарея",
            "bloating": "Вздутие живота",
            "heartburn": "Изжога",
            "loss_of_appetite": "Потеря аппетита",
            "sweating": "Повышенная потливость",
            "skin_rashes": "Кожные высыпания",
            "xanthelasma": "Желтые бляшки на веках",
            "sleep_apnea": "Храп/остановки дыхания во сне"
        }
    
    def setup_conflicting_symptoms(self):
        self.conflicting_groups = [
            {
                'name': 'Изменение веса',
                'symptoms': ['weight_loss', 'weight_gain'],
                'message': 'Нельзя одновременно выбрать "Потеря веса" и "Набор веса".\n\nЭто взаимно исключающие симптомы.'
            },
            {
                'name': 'Сон',
                'symptoms': ['insomnia', 'sleep_apnea'],
                'message': 'Симптомы "Бессонница" и "Храп/остановки дыхания" редко сочетаются.\n\nРекомендуется выбрать основной симптом.'
            },
            {
                'name': 'Дыхание',
                'symptoms': ['shortness_breath', 'wheezing', 'chest_tightness'],
                'message': 'Эти респираторные симптомы часто связаны.\n\nНо для точной диагностики выберите основной.'
            }
        ]
        
        for group in self.conflicting_groups:
            if len(group['symptoms']) > 1:
                for symptom_key in group['symptoms']:
                    if symptom_key in self.symptom_vars:
                        self.symptom_vars[symptom_key].trace_add('write', 
                            lambda *args, g=group, ck=symptom_key: self.check_conflict(g, ck))
    
    def check_conflict(self, group: Dict, changed_key: str):
        selected = []
        for symptom_key in group['symptoms']:
            if symptom_key in self.symptom_vars and self.symptom_vars[symptom_key].get():
                selected.append(symptom_key)
        
        if len(selected) > 1:
            if self.symptom_vars[changed_key].get():
                for symptom_key in group['symptoms']:
                    if symptom_key != changed_key and symptom_key in self.symptom_vars:
                        if self.symptom_vars[symptom_key].get():
                            self.symptom_vars[symptom_key].set(False)
                
                messagebox.showwarning(
                    "Конфликт симптомов",
                    f"❌ {group['message']}\n\n✅ Оставлен только симптом: '{self.symptom_labels.get(changed_key, changed_key)}'"
                )
    
    def create_widgets(self):
        """Создание интерфейса с увеличенными элементами"""
        
        top_bar = ctk.CTkFrame(self, height=100, corner_radius=0, fg_color=COLORS["primary"])
        top_bar.pack(fill=tk.X, side=tk.TOP)
        top_bar.pack_propagate(False)
        
        title_label = ctk.CTkLabel(
            top_bar, 
            text="🏥 Медицинская Диагностическая Система | Diagnostics Pro Enhanced v3.0", 
            font=ctk.CTkFont(size=32, weight="bold"),
            text_color="white"
        )
        title_label.pack(side=tk.LEFT, padx=25, pady=15)
        
        self.mode_toggle_btn = ctk.CTkButton(
            top_bar, text="📟 Оконный режим", command=self.toggle_fullscreen,
            font=ctk.CTkFont(size=20, weight="bold"), width=220, height=60,
            fg_color=COLORS["primary_light"], hover_color="#0D47A1",
            corner_radius=15
        )
        self.mode_toggle_btn.pack(side=tk.RIGHT, padx=25, pady=15)
        
        self.tabview = ctk.CTkTabview(self, corner_radius=20, fg_color="white", segmented_button_fg_color=COLORS["surface_light"])
        self.tabview.pack(fill=tk.BOTH, expand=True, padx=20, pady=(5,20))
        
        self.tab_basic = self.tabview.add("📊 Основные данные")
        self.tab_labs = self.tabview.add("🔬 Анализы крови")
        self.tab_symptoms = self.tabview.add("🤒 Симптомы")
        self.tab_results = self.tabview.add("📋 Результаты диагностики")
        
        for tab_name in ["📊 Основные данные", "🔬 Анализы крови", "🤒 Симптомы", "📋 Результаты диагностики"]:
            if tab_name in self.tabview._segmented_button._buttons_dict:
                button = self.tabview._segmented_button._buttons_dict[tab_name]
                button.configure(font=self.tab_font, height=75, width=250, corner_radius=15)
        
        self.create_basic_tab()
        self.create_labs_tab()
        self.create_symptoms_tab()
        self.create_results_tab()
        self.create_button_panel()
    
    def create_basic_tab(self):
        """Вкладка с основными данными"""
        main_frame = ctk.CTkScrollableFrame(self.tab_basic, fg_color=COLORS["background"])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=25, pady=25)
        
        personal_frame = ctk.CTkFrame(main_frame, corner_radius=20, fg_color="white", border_width=2, border_color=COLORS["border"])
        personal_frame.pack(fill=tk.X, padx=15, pady=15)
        
        ctk.CTkLabel(personal_frame, text="👤 Личная информация", font=self.section_font, text_color=COLORS["primary"]).pack(anchor=tk.W, padx=30, pady=(20,15))
        
        info_grid = ctk.CTkFrame(personal_frame, fg_color="transparent")
        info_grid.pack(fill=tk.X, padx=30, pady=15)
        
        ctk.CTkLabel(info_grid, text="ФИО пациента:", font=self.label_font, text_color=COLORS["text"]).grid(row=0, column=0, sticky=tk.W, padx=10, pady=15)
        name_entry = ctk.CTkEntry(info_grid, textvariable=self.vars['full_name'], width=500, font=self.entry_font, height=55, corner_radius=10)
        name_entry.grid(row=0, column=1, padx=10, pady=15)
        self.vars['full_name'].trace_add('write', self.on_name_entry_change)
        
        ctk.CTkLabel(info_grid, text="Город:", font=self.label_font, text_color=COLORS["text"]).grid(row=0, column=2, sticky=tk.W, padx=10, pady=15)
        city_entry = ctk.CTkEntry(info_grid, textvariable=self.vars['city'], width=400, font=self.entry_font, height=55, corner_radius=10)
        city_entry.grid(row=0, column=3, padx=10, pady=15)
        self.vars['city'].trace_add('write', self.on_city_entry_change)
        
        ctk.CTkLabel(info_grid, text="Пол:", font=self.label_font, text_color=COLORS["text"]).grid(row=1, column=0, sticky=tk.W, padx=10, pady=15)
        gender_frame = ctk.CTkFrame(info_grid, fg_color="transparent")
        gender_frame.grid(row=1, column=1, padx=10, pady=15)
        ctk.CTkRadioButton(gender_frame, text="Мужской", variable=self.vars['gender'], value="male", font=self.label_font).pack(side=tk.LEFT, padx=15)
        ctk.CTkRadioButton(gender_frame, text="Женский", variable=self.vars['gender'], value="female", font=self.label_font).pack(side=tk.LEFT, padx=15)
        
        ctk.CTkLabel(info_grid, text="Возраст (лет):", font=self.label_font, text_color=COLORS["text"]).grid(row=1, column=2, sticky=tk.W, padx=10, pady=15)
        age_entry = ctk.CTkEntry(info_grid, textvariable=self.vars['age'], width=250, font=self.entry_font, height=55, corner_radius=10, validate="key", validatecommand=self.vcmd_int)
        age_entry.grid(row=1, column=3, padx=10, pady=15)
        
        ctk.CTkLabel(info_grid, text="Вес (кг):", font=self.label_font, text_color=COLORS["text"]).grid(row=2, column=0, sticky=tk.W, padx=10, pady=15)
        weight_entry = ctk.CTkEntry(info_grid, textvariable=self.vars['weight'], width=250, font=self.entry_font, height=55, corner_radius=10, validate="key", validatecommand=self.vcmd_float)
        weight_entry.grid(row=2, column=1, padx=10, pady=15)
        
        ctk.CTkLabel(info_grid, text="Рост (см):", font=self.label_font, text_color=COLORS["text"]).grid(row=2, column=2, sticky=tk.W, padx=10, pady=15)
        height_entry = ctk.CTkEntry(info_grid, textvariable=self.vars['height'], width=250, font=self.entry_font, height=55, corner_radius=10, validate="key", validatecommand=self.vcmd_float)
        height_entry.grid(row=2, column=3, padx=10, pady=15)
        
        lifestyle_frame = ctk.CTkFrame(main_frame, corner_radius=20, fg_color="white", border_width=2, border_color=COLORS["border"])
        lifestyle_frame.pack(fill=tk.X, padx=15, pady=15)
        
        ctk.CTkLabel(lifestyle_frame, text="🏃 Образ жизни", font=self.section_font, text_color=COLORS["primary"]).pack(anchor=tk.W, padx=30, pady=(20,15))
        
        lifestyle_grid = ctk.CTkFrame(lifestyle_frame, fg_color="transparent")
        lifestyle_grid.pack(fill=tk.X, padx=30, pady=15)
        
        ctk.CTkLabel(lifestyle_grid, text="Курение:", font=self.label_font, text_color=COLORS["text"]).grid(row=0, column=0, sticky=tk.W, padx=10, pady=15)
        ctk.CTkCheckBox(lifestyle_grid, text="Да", variable=self.vars['smoking'], font=self.checkbox_font).grid(row=0, column=1, padx=10, pady=15)
        
        ctk.CTkLabel(lifestyle_grid, text="Сигарет в день (макс. 40):", font=self.label_font, text_color=COLORS["text"]).grid(row=0, column=2, sticky=tk.W, padx=10, pady=15)
        self.cigarettes_entry = ctk.CTkEntry(
            lifestyle_grid, 
            textvariable=self.vars['cigarettes'], 
            width=250, 
            font=self.entry_font, 
            height=55, 
            corner_radius=10,
            placeholder_text="Включите 'Курение' для ввода",
            state="disabled",
            validate="key",
            validatecommand=self.vcmd_int
        )
        self.cigarettes_entry.grid(row=0, column=3, padx=10, pady=15)
        
        ctk.CTkLabel(lifestyle_grid, text="Алкоголь:", font=self.label_font, text_color=COLORS["text"]).grid(row=1, column=0, sticky=tk.W, padx=10, pady=15)
        alcohol_values = ["никогда", "редко (1-2 раза/мес)", "умеренно (1-2 раза/нед)", "часто (ежедневно)"]
        ctk.CTkComboBox(lifestyle_grid, values=alcohol_values, variable=self.vars['alcohol'], width=450, font=self.entry_font, height=55, corner_radius=10).grid(row=1, column=1, columnspan=3, padx=10, pady=15, sticky=tk.W)
        
        ctk.CTkLabel(lifestyle_grid, text="Физ. активность:", font=self.label_font, text_color=COLORS["text"]).grid(row=2, column=0, sticky=tk.W, padx=10, pady=15)
        activity_values = ["низкая (сидячая работа)", "умеренная (прогулки, зарядка)", "высокая (спорт 3+ раз/нед)"]
        ctk.CTkComboBox(lifestyle_grid, values=activity_values, variable=self.vars['activity'], width=550, font=self.entry_font, height=55, corner_radius=10).grid(row=2, column=1, columnspan=3, padx=10, pady=15, sticky=tk.W)
        
        ctk.CTkLabel(lifestyle_grid, text="Сон (часов):", font=self.label_font, text_color=COLORS["text"]).grid(row=3, column=0, sticky=tk.W, padx=10, pady=15)
        
        sleep_frame = ctk.CTkFrame(lifestyle_grid, fg_color="transparent")
        sleep_frame.grid(row=3, column=1, columnspan=3, padx=10, pady=15, sticky=tk.W)
        
        def update_from_slider(*args):
            total = self.vars['sleep_total'].get()
            hours = int(total)
            minutes = int((total - hours) * 60)
            if minutes >= 60:
                hours += 1
                minutes = 0
            if hours > 12:
                hours = 12
                minutes = 0
            self.vars['sleep_hours'].set(hours)
            self.vars['sleep_minutes'].set(minutes)
        
        def update_to_slider(*args):
            hours = self.vars['sleep_hours'].get()
            minutes = self.vars['sleep_minutes'].get()
            
            if minutes < 0:
                minutes = 0
                self.vars['sleep_minutes'].set(0)
            elif minutes > 59:
                minutes = 59
                self.vars['sleep_minutes'].set(59)
            
            if hours < 0:
                hours = 0
                self.vars['sleep_hours'].set(0)
            elif hours > 12:
                hours = 12
                self.vars['sleep_hours'].set(12)
            
            total = hours + minutes / 60.0
            self.vars['sleep_total'].set(total)
        
        sleep_slider = ctk.CTkSlider(sleep_frame, from_=0, to=12, variable=self.vars['sleep_total'], width=500, height=35)
        sleep_slider.pack(side=tk.LEFT, padx=(0, 25))
        
        self.vars['sleep_total'].trace_add('write', update_from_slider)
        
        ctk.CTkLabel(sleep_frame, text="Часы:", font=ctk.CTkFont(size=18), text_color=COLORS["text"]).pack(side=tk.LEFT, padx=(0, 10))
        hours_entry = ctk.CTkEntry(sleep_frame, textvariable=self.vars['sleep_hours'], width=120, font=self.entry_font, height=50, corner_radius=10, validate="key", validatecommand=self.vcmd_int)
        hours_entry.pack(side=tk.LEFT, padx=(0, 25))
        hours_entry.bind('<KeyRelease>', lambda e: update_to_slider())
        
        ctk.CTkLabel(sleep_frame, text="Минуты:", font=ctk.CTkFont(size=18), text_color=COLORS["text"]).pack(side=tk.LEFT, padx=(0, 10))
        minutes_entry = ctk.CTkEntry(sleep_frame, textvariable=self.vars['sleep_minutes'], width=120, font=self.entry_font, height=50, corner_radius=10, validate="key", validatecommand=self.vcmd_int)
        minutes_entry.pack(side=tk.LEFT, padx=(0, 15))
        minutes_entry.bind('<KeyRelease>', lambda e: update_to_slider())
        
        ctk.CTkLabel(sleep_frame, text="(0-12 часов)", font=ctk.CTkFont(size=16), text_color=COLORS["text_secondary"]).pack(side=tk.LEFT)
        
        update_to_slider()
        
        stress_frame = ctk.CTkFrame(main_frame, corner_radius=20, fg_color="white", border_width=2, border_color=COLORS["border"])
        stress_frame.pack(fill=tk.X, padx=15, pady=15)
        
        ctk.CTkLabel(stress_frame, text="😰 Уровень стресса", font=self.section_font, text_color=COLORS["primary"]).pack(anchor=tk.W, padx=30, pady=(20,15))
        
        stress_grid = ctk.CTkFrame(stress_frame, fg_color="transparent")
        stress_grid.pack(fill=tk.X, padx=30, pady=15)
        
        ctk.CTkLabel(stress_grid, text="Шкала 1-100:", font=self.label_font, text_color=COLORS["text"]).grid(row=0, column=0, padx=10, pady=15)
        
        stress_slider = ctk.CTkSlider(stress_grid, from_=1, to=100, variable=self.vars['stress'], width=800, height=35)
        stress_slider.grid(row=0, column=1, padx=15, pady=15)
        
        stress_value_label = ctk.CTkLabel(stress_grid, text="30", font=self.label_font, width=80, text_color=COLORS["primary"])
        stress_value_label.grid(row=0, column=2, padx=10, pady=15)
        
        stress_examples_frame = ctk.CTkFrame(stress_grid, fg_color="transparent")
        stress_examples_frame.grid(row=1, column=0, columnspan=3, pady=25, sticky=tk.W)
        
        ctk.CTkLabel(stress_examples_frame, text="📋 Примеры:", font=ctk.CTkFont(size=20, weight="bold"), text_color=COLORS["primary"]).pack(anchor=tk.W)
        
        examples = [
            ("1-10", "Спокойствие, отсутствие стресса"),
            ("11-30", "Небольшой стресс, рабочие моменты"),
            ("31-50", "Умеренный стресс, дедлайны"),
            ("51-70", "Высокий стресс, проблемы в семье/на работе"),
            ("71-85", "Очень высокий стресс, развод, увольнение"),
            ("86-100", "Критический стресс, смерть близкого, тяжелая травма")
        ]
        
        for range_str, desc in examples:
            frame = ctk.CTkFrame(stress_examples_frame, fg_color="transparent")
            frame.pack(anchor=tk.W, pady=8)
            ctk.CTkLabel(frame, text=f"{range_str}:", font=ctk.CTkFont(size=18, weight="bold"), text_color=COLORS["primary"]).pack(side=tk.LEFT, padx=5)
            ctk.CTkLabel(frame, text=desc, font=ctk.CTkFont(size=17), text_color=COLORS["text"]).pack(side=tk.LEFT, padx=5)
        
        def update_stress_label(*args):
            stress_value_label.configure(text=str(self.vars['stress'].get()))
        
        self.vars['stress'].trace_add("write", update_stress_label)
    
    def create_labs_tab(self):
        """Вкладка с анализами"""
        labs_frame = ctk.CTkScrollableFrame(self.tab_labs, fg_color=COLORS["background"])
        labs_frame.pack(fill=tk.BOTH, expand=True, padx=25, pady=25)
        
        ctk.CTkLabel(labs_frame, text="🔬 Лабораторные показатели", font=self.title_font, text_color=COLORS["primary"]).pack(anchor=tk.W, pady=25)
        
        labs = [
            ("Систолическое АД (мм рт.ст.)", "bp_sys", 120, "норма <130"),
            ("Диастолическое АД (мм рт.ст.)", "bp_dia", 80, "норма <85"),
            ("Глюкоза (ммоль/л)", "glucose", 5.5, "норма 3.9-6.1"),
            ("Общий холестерин (ммоль/л)", "cholesterol", 5.0, "норма <5.0"),
            ("Гемоглобин (г/л)", "hemoglobin", 140, "муж:130-170 | жен:120-155"),
            ("АЛТ (Ед/л)", "alt", 25, "норма <40"),
            ("АСТ (Ед/л)", "ast", 25, "норма <40"),
            ("ТТГ (мкМЕ/мл)", "tsh", 2.0, "норма 0.4-4.0"),
            ("Витамин D (нг/мл)", "vitamin_d", 30, "норма >30")
        ]
        
        for label, key, default, hint in labs:
            frame = ctk.CTkFrame(labs_frame, corner_radius=15, fg_color="white", border_width=2, border_color=COLORS["border"])
            frame.pack(fill=tk.X, padx=15, pady=12)
            
            ctk.CTkLabel(frame, text=label, width=450, anchor=tk.W, font=self.label_font, text_color=COLORS["text"]).pack(side=tk.LEFT, padx=25, pady=20)
            
            if isinstance(default, int):
                entry = ctk.CTkEntry(frame, textvariable=self.vars[key], width=250, font=self.entry_font, height=55, corner_radius=10, validate="key", validatecommand=self.vcmd_int)
            else:
                entry = ctk.CTkEntry(frame, textvariable=self.vars[key], width=250, font=self.entry_font, height=55, corner_radius=10, validate="key", validatecommand=self.vcmd_float)
            
            entry.pack(side=tk.LEFT, padx=25, pady=20)
            ctk.CTkLabel(frame, text=hint, text_color=COLORS["text_secondary"], font=ctk.CTkFont(size=17)).pack(side=tk.LEFT, padx=25)
    
    def create_symptoms_tab(self):
        """Вкладка с симптомами"""
        symptoms_frame = ctk.CTkScrollableFrame(self.tab_symptoms, fg_color=COLORS["background"])
        symptoms_frame.pack(fill=tk.BOTH, expand=True, padx=25, pady=25)
        
        ctk.CTkLabel(symptoms_frame, text="🤒 Симптомы (выберите имеющиеся)", font=self.title_font, text_color=COLORS["primary"]).pack(anchor=tk.W, pady=25)
        
        symptom_groups = {
            "🔴 Критические симптомы": ["chest_pain", "shortness_breath", "suicidal_thoughts", "chest_tightness"],
            "😰 Общие симптомы": ["fatigue", "fever", "weight_loss", "weight_gain", "night_sweats", "unexplained_bruising"],
            "🫀 Сердечно-сосудистые": ["headache", "dizziness", "palpitations", "tinnitus", "nosebleed"],
            "🫁 Респираторные": ["cough", "wheezing", "nocturnal_cough"],
            "🩸 Эндокринные": ["polydipsia", "polyuria", "blurred_vision", "frequent_infections", "slow_healing", "numbness_hands_feet", "cold_intolerance", "constipation", "dry_skin", "hair_loss"],
            "🦴 Опорно-двигательные": ["joint_pain", "morning_stiffness", "joint_swelling", "bone_pain", "muscle_weakness", "back_pain", "limited_mobility"],
            "🧠 Психические": ["low_mood", "anhedonia", "insomnia", "anxiety", "hopelessness", "social_withdrawal", "difficulty_concentrating"],
            "🍽️ Желудочно-кишечные": ["abdominal_pain", "nausea", "vomiting", "diarrhea", "bloating", "heartburn", "loss_of_appetite"],
            "🩹 Кожные": ["pale_skin", "dry_skin", "hair_loss", "skin_rashes", "xanthelasma", "sweating", "cold_hands", "brittle_nails"],
            "😴 Прочие": ["sleep_apnea", "insomnia", "constipation"]
        }
        
        for group_name, symptom_keys in symptom_groups.items():
            group_frame = ctk.CTkFrame(symptoms_frame, corner_radius=20, fg_color="white", border_width=2, border_color=COLORS["border"])
            group_frame.pack(fill=tk.X, padx=15, pady=12)
            
            ctk.CTkLabel(group_frame, text=group_name, font=self.section_font, text_color=COLORS["primary"]).pack(anchor=tk.W, padx=25, pady=20)
            
            symptoms_grid = ctk.CTkFrame(group_frame, fg_color="transparent")
            symptoms_grid.pack(fill=tk.X, padx=25, pady=20)
            
            row = 0
            col = 0
            for key in set(symptom_keys):
                if key in self.symptom_labels:
                    var = ctk.BooleanVar(value=False)
                    self.symptom_vars[key] = var
                    
                    if group_name == "🔴 Критические симптомы":
                        checkbox = ctk.CTkCheckBox(symptoms_grid, text=self.symptom_labels[key], variable=var, 
                                                   font=self.checkbox_font, fg_color="#C62828", hover_color="#D32F2F")
                    else:
                        checkbox = ctk.CTkCheckBox(symptoms_grid, text=self.symptom_labels[key], variable=var, 
                                                   font=self.checkbox_font, fg_color=COLORS["primary"], hover_color=COLORS["secondary"])
                    
                    checkbox.grid(row=row, column=col, padx=20, pady=12, sticky=tk.W)
                    
                    col += 1
                    if col >= 2:
                        col = 0
                        row += 1
        
        btn_frame = ctk.CTkFrame(symptoms_frame, fg_color="transparent")
        btn_frame.pack(fill=tk.X, pady=30)
        
        ctk.CTkButton(btn_frame, text="✅ Выбрать все", command=self.select_all_symptoms, font=self.button_font, height=60, 
                     fg_color=COLORS["success"], corner_radius=15).pack(side=tk.LEFT, padx=15)
        ctk.CTkButton(btn_frame, text="❌ Снять все", command=self.clear_all_symptoms, font=self.button_font, height=60, 
                     fg_color=COLORS["warning"], corner_radius=15).pack(side=tk.LEFT, padx=15)
        ctk.CTkButton(btn_frame, text="🤒 Симптомы ОРВИ", command=self.select_cold_symptoms, font=self.button_font, height=60, 
                     fg_color=COLORS["info"], corner_radius=15).pack(side=tk.LEFT, padx=15)
        ctk.CTkButton(btn_frame, text="😔 Симптомы депрессии", command=self.select_depression_symptoms, font=self.button_font, height=60, 
                     fg_color=COLORS["info"], corner_radius=15).pack(side=tk.LEFT, padx=15)
        ctk.CTkButton(btn_frame, text="❤️ Сердечно-сосудистые", command=self.select_cardiac_symptoms, font=self.button_font, height=60, 
                     fg_color=COLORS["info"], corner_radius=15).pack(side=tk.LEFT, padx=15)
    
    def select_cardiac_symptoms(self):
        self.clear_all_symptoms()
        cardiac_symptoms = ["chest_pain", "palpitations", "shortness_breath", "dizziness", "headache"]
        for key in cardiac_symptoms:
            if key in self.symptom_vars:
                self.symptom_vars[key].set(True)
    
    def select_all_symptoms(self):
        for var in self.symptom_vars.values():
            var.set(True)
    
    def clear_all_symptoms(self):
        for var in self.symptom_vars.values():
            var.set(False)
    
    def select_cold_symptoms(self):
        self.clear_all_symptoms()
        cold_symptoms = ["fever", "headache", "fatigue", "cough", "sweating", "muscle_weakness"]
        for key in cold_symptoms:
            if key in self.symptom_vars:
                self.symptom_vars[key].set(True)
    
    def select_depression_symptoms(self):
        self.clear_all_symptoms()
        depression_symptoms = ["low_mood", "anhedonia", "insomnia", "fatigue", "anxiety", "hopelessness", "social_withdrawal", "difficulty_concentrating"]
        for key in depression_symptoms:
            if key in self.symptom_vars:
                self.symptom_vars[key].set(True)
    
    def create_results_tab(self):
        """Вкладка с результатами"""
        results_container = ctk.CTkScrollableFrame(self.tab_results, fg_color=COLORS["background"])
        results_container.pack(fill=tk.BOTH, expand=True, padx=25, pady=25)
        
        self.results_text = ctk.CTkTextbox(results_container, wrap=tk.WORD, font=ctk.CTkFont(size=18), height=800, width=1400, 
                                          fg_color="white", corner_radius=15, border_width=2, border_color=COLORS["border"])
        self.results_text.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        self.results_text._textbox.tag_config("title", font=("Arial", 28, "bold"), foreground=COLORS["primary"])
        self.results_text._textbox.tag_config("disease", font=("Arial", 22, "bold"), foreground="#C62828")
        self.results_text._textbox.tag_config("section", font=("Arial", 22, "bold"), foreground=COLORS["secondary"])
        self.results_text._textbox.tag_config("warning", foreground="#C62828", font=("Arial", 20, "bold"))
        self.results_text._textbox.tag_config("high_risk", foreground="#C62828", font=("Arial", 20, "bold"))
        self.results_text._textbox.tag_config("medium_risk", foreground="#F57C00")
        self.results_text._textbox.tag_config("low_risk", foreground="#F9A825")
        self.results_text._textbox.tag_config("normal", foreground="#2E7D32")
        self.results_text._textbox.tag_config("health_issue", foreground="#E65100", font=("Arial", 19))
    
    def create_button_panel(self):
        button_frame = ctk.CTkFrame(self, height=120, fg_color="white", corner_radius=15, border_width=2, border_color=COLORS["border"])
        button_frame.pack(fill=tk.X, padx=25, pady=(5,25))
        button_frame.pack_propagate(False)
        
        left_frame = ctk.CTkFrame(button_frame, fg_color="transparent")
        left_frame.pack(side=tk.LEFT, padx=25)
        
        ctk.CTkButton(left_frame, text="🔍 Диагностика", command=self.run_diagnosis, 
                     fg_color=COLORS["primary"], hover_color=COLORS["primary_light"], font=self.button_font, height=75, width=280,
                     corner_radius=15).pack(side=tk.LEFT, padx=15)
        
        right_frame = ctk.CTkFrame(button_frame, fg_color="transparent")
        right_frame.pack(side=tk.RIGHT, padx=25)
        
        ctk.CTkButton(right_frame, text="🗑 Очистить", command=self.clear_all, 
                     fg_color=COLORS["warning"], hover_color="#E65100", font=self.button_font, height=75, width=220,
                     corner_radius=15).pack(side=tk.LEFT, padx=15)
        
        ctk.CTkButton(right_frame, text="💾 Сохранить результат", command=self.save_results, 
                     fg_color=COLORS["success"], hover_color="#1B5E20", font=self.button_font, height=75, width=300,
                     corner_radius=15).pack(side=tk.LEFT, padx=15)
        
        ctk.CTkButton(right_frame, text="❌ Выход", command=self.quit, 
                     fg_color=COLORS["danger"], hover_color="#B71C1C", font=self.button_font, height=75, width=200,
                     corner_radius=15).pack(side=tk.LEFT, padx=15)
    
    def get_patient_data(self) -> PatientData:
        gender = Gender.MALE if self.vars['gender'].get() == "male" else Gender.FEMALE
        symptoms = [key for key, var in self.symptom_vars.items() if var.get()]
        
        def get_val(key, default=None):
            if key in self.vars:
                val = self.vars[key].get()
                if val == 0 or val == "" or val is None:
                    return default
                return val
            return default
        
        alcohol_map = {"никогда": "never", "редко (1-2 раза/мес)": "rarely", 
                      "умеренно (1-2 раза/нед)": "weekly", "часто (ежедневно)": "daily"}
        
        activity_map = {"низкая (сидячая работа)": "low", "умеренная (прогулки, зарядка)": "moderate", 
                       "высокая (спорт 3+ раз/нед)": "high"}
        
        cigarettes = get_val('cigarettes', 0)
        if cigarettes > 40:
            cigarettes = 40
        
        age = get_val('age', 45)
        if age > 122:
            age = 122
        
        weight = get_val('weight', 78.0)
        if weight > 610:
            weight = 610
        
        height = get_val('height', 170.0)
        if height > 272:
            height = 272
        
        return PatientData(
            full_name=self.vars['full_name'].get(),
            city=self.vars['city'].get(),
            age=age,
            weight_kg=weight,
            height_cm=height,
            gender=gender,
            cigarettes_per_day=cigarettes if self.vars['smoking'].get() else 0,
            blood_pressure_sys=get_val('bp_sys'),
            blood_pressure_dia=get_val('bp_dia'),
            cholesterol_total=get_val('cholesterol'),
            glucose=get_val('glucose'),
            hemoglobin=get_val('hemoglobin'),
            alt=get_val('alt'),
            ast=get_val('ast'),
            tsh=get_val('tsh'),
            vitamin_d=get_val('vitamin_d'),
            smoking=get_val('smoking', False),
            alcohol_freq=alcohol_map.get(self.vars['alcohol'].get(), "never"),
            physical_activity=activity_map.get(self.vars['activity'].get(), "moderate"),
            sleep_hours=self.vars['sleep_hours'].get() + self.vars['sleep_minutes'].get() / 60.0,
            stress_level=get_val('stress', 30),
            symptoms=symptoms
        )
    
    def run_diagnosis(self):
        self.results_text.delete("1.0", tk.END)
        patient = self.get_patient_data()
        
        self.results_text.insert("1.0", "МЕДИЦИНСКАЯ ДИАГНОСТИКА\n", "title")
        self.results_text.insert(tk.END, "Метод информационно-вероятностной диагностики (М.Л. Быховский)\n", "section")
        self.results_text.insert(tk.END, "="*100 + "\n\n", "title")
        
        if patient.full_name:
            self.results_text.insert(tk.END, f"👤 Пациент: {patient.full_name}\n")
        if patient.city:
            self.results_text.insert(tk.END, f"📍 Город: {patient.city}\n")
        
        diagnosis_result = self.diagnostic_system.diagnose(patient)
        self.display_results(patient, diagnosis_result)
        self.tabview.set("📋 Результаты диагностики")
    
    def _get_additional_health_issues(self, patient: PatientData) -> List[Dict]:
        """Выявление дополнительных проблем со здоровьем на основе показателей"""
        issues = []
        
        if patient.bmi > 30:
            issues.append({"issue": "Избыточная масса тела (ожирение)", "severity": "high", "icon": "⚖️"})
        elif patient.bmi > 27:
            issues.append({"issue": "Избыточная масса тела", "severity": "medium", "icon": "⚖️"})
        elif patient.bmi < 18.5:
            issues.append({"issue": "Дефицит массы тела", "severity": "medium", "icon": "⚖️"})
        
        if patient.blood_pressure_sys:
            if patient.blood_pressure_sys >= 160:
                issues.append({"issue": "Тяжелая гипертензия (высокое давление)", "severity": "high", "icon": "❤️"})
            elif patient.blood_pressure_sys >= 140:
                issues.append({"issue": "Повышенное артериальное давление", "severity": "medium", "icon": "❤️"})
            elif patient.blood_pressure_sys <= 90:
                issues.append({"issue": "Пониженное артериальное давление", "severity": "low", "icon": "❤️"})
        
        if patient.glucose:
            if patient.glucose >= 7.0:
                issues.append({"issue": "Высокий уровень сахара (риск диабета)", "severity": "high", "icon": "🩸"})
            elif patient.glucose >= 6.1:
                issues.append({"issue": "Повышенный уровень сахара (преддиабет)", "severity": "medium", "icon": "🩸"})
        
        if patient.cholesterol_total:
            if patient.cholesterol_total >= 6.5:
                issues.append({"issue": "Очень высокий уровень холестерина", "severity": "high", "icon": "🫀"})
            elif patient.cholesterol_total >= 5.5:
                issues.append({"issue": "Повышенный уровень холестерина", "severity": "medium", "icon": "🫀"})
        
        if patient.hemoglobin:
            threshold = 130 if patient.gender == Gender.MALE else 115
            if patient.hemoglobin < threshold:
                issues.append({"issue": "Низкий уровень гемоглобина (анемия)", "severity": "medium", "icon": "🩸"})
        
        if patient.tsh:
            if patient.tsh > 6.0:
                issues.append({"issue": "Значительно снижена функция щитовидной железы", "severity": "high", "icon": "🦋"})
            elif patient.tsh > 4.0:
                issues.append({"issue": "Снижена функция щитовидной железы", "severity": "medium", "icon": "🦋"})
            elif patient.tsh < 0.3:
                issues.append({"issue": "Повышена функция щитовидной железы", "severity": "medium", "icon": "🦋"})
        
        if patient.vitamin_d:
            if patient.vitamin_d < 20:
                issues.append({"issue": "Выраженный дефицит витамина D", "severity": "high", "icon": "☀️"})
            elif patient.vitamin_d < 30:
                issues.append({"issue": "Недостаток витамина D", "severity": "medium", "icon": "☀️"})
        
        if patient.smoking:
            issues.append({"issue": "Курение (фактор риска многих заболеваний)", "severity": "high", "icon": "🚬"})
        
        if patient.alcohol_freq == "daily":
            issues.append({"issue": "Частое употребление алкоголя", "severity": "medium", "icon": "🍷"})
        
        if patient.sleep_hours < 6:
            issues.append({"issue": "Недостаточная продолжительность сна", "severity": "medium", "icon": "😴"})
        elif patient.sleep_hours > 10:
            issues.append({"issue": "Избыточная продолжительность сна", "severity": "low", "icon": "😴"})
        
        if patient.stress_level > 70:
            issues.append({"issue": "Высокий уровень стресса", "severity": "high", "icon": "😰"})
        elif patient.stress_level > 50:
            issues.append({"issue": "Повышенный уровень стресса", "severity": "medium", "icon": "😰"})
        
        return issues
    
    def display_results(self, patient: PatientData, diagnosis: Dict):
        self.results_text.insert(tk.END, "\n📊 БАЗОВЫЕ ПАРАМЕТРЫ:\n", "section")
        self.results_text.insert(tk.END, f"   • Возраст: {patient.age} лет\n")
        self.results_text.insert(tk.END, f"   • Пол: {'Мужской' if patient.gender == Gender.MALE else 'Женский'}\n")
        self.results_text.insert(tk.END, f"   • Сон: {patient.sleep_hours:.1f} часов\n")
        self.results_text.insert(tk.END, f"   • Стресс: {patient.stress_level}/100\n")
        self.results_text.insert(tk.END, f"   • Курение: {'Да (' + str(min(patient.cigarettes_per_day, 40)) + ' сигарет/день)' if patient.smoking else 'Нет'}\n")
        self.results_text.insert(tk.END, f"   • ИМТ: {patient.bmi:.1f} - ")
        
        if patient.bmi < 18.5:
            self.results_text.insert(tk.END, "Дефицит массы тела\n", "warning")
        elif patient.bmi < 25:
            self.results_text.insert(tk.END, "Норма\n", "normal")
        elif patient.bmi < 30:
            self.results_text.insert(tk.END, "Избыточный вес\n", "medium_risk")
        else:
            self.results_text.insert(tk.END, "Ожирение\n", "high_risk")
        
        if patient.symptoms:
            self.results_text.insert(tk.END, f"   • Количество симптомов: {len(patient.symptoms)}\n")
        
        health = diagnosis['general_health']
        
        breakdown = health.get('breakdown', {})
        if breakdown:
            self.results_text.insert(tk.END, "\n📈 ДЕТАЛЬНАЯ ОЦЕНКА ЗДОРОВЬЯ:\n", "section")
            self.results_text.insert(tk.END, f"   • {breakdown.get('lab_explanation', 'Показатели крови')}: -{breakdown.get('lab_penalty', 0):.1f} баллов\n")
            self.results_text.insert(tk.END, f"   • {breakdown.get('symptom_explanation', 'Симптомы')}: -{breakdown.get('symptom_penalty', 0):.1f} баллов\n")
            self.results_text.insert(tk.END, f"   • {breakdown.get('lifestyle_explanation', 'Образ жизни')}: -{breakdown.get('lifestyle_penalty', 0):.1f} баллов\n")
            self.results_text.insert(tk.END, f"   • Влияние болезней: -{breakdown.get('disease_penalty', 0):.1f} баллов\n")
            self.results_text.insert(tk.END, f"   • {breakdown.get('bonus_explanation', 'Бонус')}: +{breakdown.get('bonus', 0):.1f} баллов\n")
            self.results_text.insert(tk.END, f"   • Коррекция по возрасту: {breakdown.get('age_factor', 1.0):.2f}\n")
            
            symptom_counts = breakdown.get('symptom_counts', {})
            if symptom_counts:
                self.results_text.insert(tk.END, f"   • Критических симптомов (требуют врача): {symptom_counts.get('critical', 0)}\n")
                self.results_text.insert(tk.END, f"   • Тяжёлых симптомов: {symptom_counts.get('severe', 0)}\n")
        
        self.results_text.insert(tk.END, "\n" + "="*100 + "\n", "title")
        self.results_text.insert(tk.END, "🏥 ВОЗМОЖНЫЕ ЗАБОЛЕВАНИЯ И ПРОБЛЕМЫ СО ЗДОРОВЬЕМ\n", "section")
        self.results_text.insert(tk.END, "="*100 + "\n\n", "title")
        
        if diagnosis['diagnoses']:
            self.results_text.insert(tk.END, "🔴 ВЫЯВЛЕННЫЕ ЗАБОЛЕВАНИЯ (по симптомам и анализам):\n", "warning")
            self.results_text.insert(tk.END, "   (Требуют внимания и возможного лечения)\n\n")
            
            for i, diag in enumerate(diagnosis['diagnoses'], 1):
                prob = diag['probability']
                
                if prob >= 0.5:
                    prob_emoji = "🔴🔴🔴"
                    prob_text = "Очень высокая вероятность"
                    risk_level = "high_risk"
                elif prob >= 0.3:
                    prob_emoji = "🟠🟠"
                    prob_text = "Средняя вероятность"
                    risk_level = "medium_risk"
                else:
                    prob_emoji = "🟡"
                    prob_text = "Низкая вероятность"
                    risk_level = "low_risk"
                
                self.results_text.insert(tk.END, f"   {prob_emoji} {i}. {diag['disease']}\n", risk_level)
                self.results_text.insert(tk.END, f"      • Вероятность: {prob*100:.0f}% — {prob_text}\n")
                self.results_text.insert(tk.END, f"      • Достоверность диагноза: {diag['confidence']}\n\n")
        else:
            self.results_text.insert(tk.END, "🔴 ВЫЯВЛЕННЫЕ ЗАБОЛЕВАНИЯ:\n", "warning")
            self.results_text.insert(tk.END, "   ✅ Значимых заболеваний не выявлено\n\n")
        
        additional_issues = self._get_additional_health_issues(patient)
        
        if additional_issues:
            self.results_text.insert(tk.END, "🟠 ДОПОЛНИТЕЛЬНЫЕ ПРОБЛЕМЫ СО ЗДОРОВЬЕМ:\n", "section")
            self.results_text.insert(tk.END, "   (Требуют коррекции образа жизни или наблюдения)\n\n")
            
            for issue in additional_issues:
                severity = issue["severity"]
                if severity == "high":
                    tag = "high_risk"
                elif severity == "medium":
                    tag = "medium_risk"
                else:
                    tag = "low_risk"
                
                self.results_text.insert(tk.END, f"   {issue['icon']} • {issue['issue']}\n", tag)
            self.results_text.insert(tk.END, "\n")
        else:
            self.results_text.insert(tk.END, "🟠 ДОПОЛНИТЕЛЬНЫЕ ПРОБЛЕМЫ СО ЗДОРОВЬЕМ:\n", "section")
            self.results_text.insert(tk.END, "   ✅ Дополнительных проблем не выявлено\n\n")
        
        self.results_text.insert(tk.END, "⚠️ ФАКТОРЫ РИСКА:\n", "warning")
        risk_factors = []
        
        if patient.smoking:
            risk_factors.append("🚬 Курение")
        if patient.bmi > 30:
            risk_factors.append("⚖️ Ожирение")
        elif patient.bmi > 27:
            risk_factors.append("⚖️ Избыточный вес")
        if patient.blood_pressure_sys and patient.blood_pressure_sys >= 140:
            risk_factors.append("❤️ Повышенное давление")
        if patient.glucose and patient.glucose >= 6.1:
            risk_factors.append("🩸 Повышенный сахар")
        if patient.cholesterol_total and patient.cholesterol_total >= 5.5:
            risk_factors.append("🫀 Повышенный холестерин")
        if patient.stress_level > 50:
            risk_factors.append("😰 Хронический стресс")
        if patient.sleep_hours < 6:
            risk_factors.append("😴 Недосыпание")
        if patient.alcohol_freq == "daily":
            risk_factors.append("🍷 Злоупотребление алкоголем")
        if patient.physical_activity == "low":
            risk_factors.append("🏃 Малоподвижный образ жизни")
        
        if risk_factors:
            for rf in risk_factors:
                self.results_text.insert(tk.END, f"   • {rf}\n")
        else:
            self.results_text.insert(tk.END, "   ✅ Значимых факторов риска не выявлено\n")
        
        self.results_text.insert(tk.END, "\n💡 РЕКОМЕНДАЦИЯ:\n", "section")
        self.results_text.insert(tk.END, f"   {health.get('recommendation', '')}\n")
        
        self.results_text.insert(tk.END, "\n" + "="*100 + "\n", "title")
        self.results_text.insert(tk.END, "⚠️  ВАЖНО:\n", "warning")
        self.results_text.insert(tk.END, "   • Данная система носит информационно-справочный характер\n")
        self.results_text.insert(tk.END, "   • Для постановки точного диагноза обратитесь к врачу\n")
        self.results_text.insert(tk.END, "   • Не занимайтесь самолечением на основе данного отчета\n\n", "warning")
        self.results_text.insert(tk.END, f"📅 Отчет сгенерирован: {diagnosis['timestamp']}\n")
    
    def save_results(self):
        try:
            content = self.results_text.get("1.0", tk.END).strip()
            if not content or "МЕДИЦИНСКАЯ ДИАГНОСТИКА" not in content:
                messagebox.showwarning("Предупреждение", "Нет результатов для сохранения! Сначала проведите диагностику.")
                return
            
            patient_name = self.vars['full_name'].get().replace(" ", "_") if self.vars['full_name'].get() else "Пациент"
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            default_filename = f"Диагноз_{patient_name}_{timestamp}.txt"
            
            filepath = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt")],
                initialfile=default_filename
            )
            
            if filepath:
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(content)
                messagebox.showinfo("Успех", f"Результат сохранён:\n{filepath}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить файл:\n{str(e)}")
    
    def clear_all(self):
        self.vars['full_name'].set("")
        self.vars['city'].set("")
        self.vars['age'].set(45)
        self.vars['weight'].set(78)
        self.vars['height'].set(170)
        self.vars['gender'].set("male")
        self.vars['smoking'].set(False)
        self.vars['cigarettes'].set(0)
        self.vars['alcohol'].set("никогда")
        self.vars['activity'].set("умеренная (прогулки, зарядка)")
        self.vars['sleep_hours'].set(7)
        self.vars['sleep_minutes'].set(0)
        self.vars['sleep_total'].set(7.0)
        self.vars['stress'].set(30)
        
        default_lab_values = {
            'bp_sys': 120,
            'bp_dia': 80,
            'glucose': 5.5,
            'cholesterol': 5.0,
            'hemoglobin': 140,
            'alt': 25,
            'ast': 25,
            'tsh': 2.0,
            'vitamin_d': 30
        }
        
        for key, default_value in default_lab_values.items():
            if key in self.vars:
                if isinstance(self.vars[key], (ctk.IntVar, tk.IntVar)):
                    self.vars[key].set(int(default_value))
                else:
                    self.vars[key].set(float(default_value))
        
        self.clear_all_symptoms()
        self.results_text.delete("1.0", tk.END)
        messagebox.showinfo("Очистка", "Все данные успешно очищены!")


# ========== ЗАПУСК ПРИЛОЖЕНИЯ ==========
if __name__ == "__main__":
    app = MedicalDiagnosisApp()
    app.mainloop()