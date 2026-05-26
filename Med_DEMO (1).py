import tkinter as tk
from tkinter import messagebox, filedialog
import customtkinter as ctk
from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass, field
from enum import Enum
import warnings
import os
import json
import re

warnings.filterwarnings('ignore')

# ========== НАСТРОЙКИ CUSTOMTKINTER ==========
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

ctk.set_widget_scaling(1.1)
ctk.set_window_scaling(1.0)

COLORS = {
    "primary": "#0D47A1",
    "primary_light": "#1565C0",
    "secondary": "#1976D2",
    "accent": "#42A5F5",
    "background": "#E8F4FD",
    "surface": "#FFFFFF",
    "text": "#0D47A1",
    "text_secondary": "#546E7A",
    "success": "#2E7D32",
    "warning": "#F57C00",
    "danger": "#C62828",
    "border": "#BBDEFB"
}

# ========== 1. МОДЕЛИ ДАННЫХ (УПРОЩЕННЫЕ) ==========
class Gender(Enum):
    MALE = "male"
    FEMALE = "female"

@dataclass
class PatientData:
    """Упрощенные данные пациента для демоверсии"""
    full_name: str = ""
    age: int = 45
    weight_kg: float = 78.0
    height_cm: float = 170.0
    gender: Gender = Gender.MALE
    smoking: bool = False
    symptoms: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        self.bmi = self.weight_kg / ((self.height_cm / 100) ** 2)

# ========== 2. УПРОЩЕННАЯ СИСТЕМА ОЦЕНКИ ==========
class DemoHealthAssessment:
    """Демоверсия - только базовая оценка"""
    
    def assess_health(self, patient: PatientData) -> Dict:
        """Упрощенная оценка здоровья"""
        
        # Базовая оценка ИМТ
        if patient.bmi < 18.5:
            bmi_status = "Дефицит массы тела"
            bmi_score = -15
        elif patient.bmi < 25:
            bmi_status = "Норма"
            bmi_score = 0
        elif patient.bmi < 30:
            bmi_status = "Избыточный вес"
            bmi_score = -10
        else:
            bmi_status = "Ожирение"
            bmi_score = -20
        
        # Оценка возраста
        if patient.age > 60:
            age_penalty = -10
        elif patient.age > 50:
            age_penalty = -5
        else:
            age_penalty = 0
        
        # Оценка курения
        smoking_penalty = -15 if patient.smoking else 0
        
        # Оценка симптомов (ограниченное количество)
        symptom_penalty = -min(len(patient.symptoms) * 3, 20)
        
        # Базовая оценка
        base_score = 85
        total_score = base_score + bmi_score + age_penalty + smoking_penalty + symptom_penalty
        total_score = max(0, min(100, total_score))
        
        if total_score >= 80:
            grade = "Хорошее здоровье"
            color = "#2E7D32"
            icon = "👍"
            recommendation = "Поддерживайте здоровый образ жизни."
        elif total_score >= 60:
            grade = "Удовлетворительное здоровье"
            color = "#F57C00"
            icon = "⚠️"
            recommendation = "Рекомендуется консультация врача."
        else:
            grade = "Требуется внимание к здоровью"
            color = "#C62828"
            icon = "⚠️⚠️"
            recommendation = "Рекомендуется пройти медицинское обследование."
        
        return {
            'score': total_score,
            'grade': grade,
            'color': color,
            'icon': icon,
            'recommendation': recommendation,
            'bmi_status': bmi_status
        }

# ========== 3. ДИАГНОСТИЧЕСКАЯ СИСТЕМА (ДЕМО) ==========
class DemoDiagnosticSystem:
    """Демоверсия - только основные заболевания"""
    
    def __init__(self):
        self.health_engine = DemoHealthAssessment()
        
        # Базовые вероятности для демо
        self.base_rates = {
            "obesity": 0.30,
            "diabetes_risk": 0.15,
            "hypertension_risk": 0.25
        }
    
    def diagnose(self, patient: PatientData) -> Dict:
        """Упрощенная диагностика"""
        results = []
        
        # Проверка ожирения
        if patient.bmi >= 30:
            results.append({
                "disease": "Ожирение",
                "probability": 0.75,
                "risk_level": "Высокий"
            })
        elif patient.bmi >= 27:
            results.append({
                "disease": "Избыточная масса тела",
                "probability": 0.60,
                "risk_level": "Средний"
            })
        
        # Проверка риска диабета (возраст + вес)
        if patient.age > 45 and patient.bmi > 28:
            results.append({
                "disease": "Риск сахарного диабета 2 типа",
                "probability": 0.55,
                "risk_level": "Средний"
            })
        
        # Проверка риска гипертонии (возраст)
        if patient.age > 50:
            results.append({
                "disease": "Риск гипертонической болезни",
                "probability": 0.50,
                "risk_level": "Средний"
            })
        
        # Анализ симптомов (ограниченный набор)
        if "fatigue" in patient.symptoms and "headache" in patient.symptoms:
            results.append({
                "disease": "Хронический стресс / переутомление",
                "probability": 0.65,
                "risk_level": "Средний"
            })
        
        if "chest_pain" in patient.symptoms or "shortness_breath" in patient.symptoms:
            results.append({
                "disease": "Требуется консультация кардиолога",
                "probability": 0.70,
                "risk_level": "Высокий"
            })
        
        health_assessment = self.health_engine.assess_health(patient)
        
        return {
            'diagnoses': results[:3],
            'general_health': health_assessment,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'is_demo': True
        }

# ========== 4. ГЛАВНОЕ ПРИЛОЖЕНИЕ (ДЕМО) ==========
class MedicalDiagnosisDemo(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.configure(fg_color=COLORS["background"])
        
        # Шрифты
        self.title_font = ctk.CTkFont(size=28, weight="bold")
        self.section_font = ctk.CTkFont(size=22, weight="bold")
        self.label_font = ctk.CTkFont(size=18)
        self.entry_font = ctk.CTkFont(size=16)
        self.button_font = ctk.CTkFont(size=18, weight="bold")
        
        self.title("🏥 Медицинская Диагностика - ДЕМО ВЕРСИЯ")
        self.geometry("1400x900")
        self.minsize(1200, 700)
        
        self.diagnostic_system = DemoDiagnosticSystem()
        
        self.vars = {}
        self.symptom_vars = {}
        
        self.init_vars()
        self.init_symptoms()
        self.create_widgets()
        self.show_demo_warning()
    
    def show_demo_warning(self):
        """Показать предупреждение о демо-версии"""
        demo_frame = ctk.CTkFrame(self, fg_color=COLORS["warning"], corner_radius=10)
        demo_frame.pack(fill=tk.X, padx=20, pady=(10, 0))
        
        demo_text = ctk.CTkLabel(
            demo_frame,
            text="⚠️ ДЕМО-ВЕРСИЯ ⚠️\nОграниченный функционал: только базовые показатели, без лабораторных анализов и полной диагностики",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="white",
            justify="center"
        )
        demo_text.pack(pady=10)
    
    def init_vars(self):
        """Инициализация переменных"""
        self.vars['full_name'] = ctk.StringVar(value="")
        self.vars['age'] = ctk.IntVar(value=45)
        self.vars['weight'] = ctk.DoubleVar(value=78.0)
        self.vars['height'] = ctk.DoubleVar(value=170.0)
        self.vars['gender'] = ctk.StringVar(value="male")
        self.vars['smoking'] = ctk.BooleanVar(value=False)
    
    def init_symptoms(self):
        """Инициализация симптомов (ограниченный набор)"""
        self.symptom_labels = {
            "fatigue": "Хроническая усталость/слабость",
            "headache": "Головные боли",
            "chest_pain": "Боли в груди",
            "shortness_breath": "Одышка",
            "dizziness": "Головокружение",
            "cough": "Кашель",
            "joint_pain": "Боли в суставах"
        }
    
    def create_widgets(self):
        """Создание интерфейса"""
        
        # Верхняя панель
        top_bar = ctk.CTkFrame(self, height=80, corner_radius=0, fg_color=COLORS["primary"])
        top_bar.pack(fill=tk.X, side=tk.TOP)
        top_bar.pack_propagate(False)
        
        title_label = ctk.CTkLabel(
            top_bar, 
            text="🏥 Медицинская Диагностика - ДЕМО ВЕРСИЯ", 
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="white"
        )
        title_label.pack(pady=20)
        
        # Основной контейнер с вкладками
        self.tabview = ctk.CTkTabview(self, corner_radius=20, fg_color="white")
        self.tabview.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        self.tab_basic = self.tabview.add("📊 Основные данные")
        self.tab_symptoms = self.tabview.add("🤒 Симптомы")
        self.tab_results = self.tabview.add("📋 Результаты")
        
        self.create_basic_tab()
        self.create_symptoms_tab()
        self.create_results_tab()
        self.create_button_panel()
    
    def create_basic_tab(self):
        """Вкладка с основными данными"""
        main_frame = ctk.CTkScrollableFrame(self.tab_basic, fg_color=COLORS["background"])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Личная информация
        personal_frame = ctk.CTkFrame(main_frame, corner_radius=15, fg_color="white", border_width=2, border_color=COLORS["border"])
        personal_frame.pack(fill=tk.X, padx=15, pady=15)
        
        ctk.CTkLabel(personal_frame, text="👤 Личная информация", font=self.section_font, text_color=COLORS["primary"]).pack(anchor=tk.W, padx=25, pady=15)
        
        info_grid = ctk.CTkFrame(personal_frame, fg_color="transparent")
        info_grid.pack(fill=tk.X, padx=25, pady=15)
        
        # ФИО
        ctk.CTkLabel(info_grid, text="ФИО:", font=self.label_font).grid(row=0, column=0, sticky=tk.W, padx=10, pady=10)
        ctk.CTkEntry(info_grid, textvariable=self.vars['full_name'], width=400, font=self.entry_font, height=45).grid(row=0, column=1, padx=10, pady=10)
        
        # Пол
        ctk.CTkLabel(info_grid, text="Пол:", font=self.label_font).grid(row=0, column=2, sticky=tk.W, padx=10, pady=10)
        gender_frame = ctk.CTkFrame(info_grid, fg_color="transparent")
        gender_frame.grid(row=0, column=3, padx=10, pady=10)
        ctk.CTkRadioButton(gender_frame, text="Мужской", variable=self.vars['gender'], value="male", font=self.label_font).pack(side=tk.LEFT, padx=10)
        ctk.CTkRadioButton(gender_frame, text="Женский", variable=self.vars['gender'], value="female", font=self.label_font).pack(side=tk.LEFT, padx=10)
        
        # Возраст
        ctk.CTkLabel(info_grid, text="Возраст (лет):", font=self.label_font).grid(row=1, column=0, sticky=tk.W, padx=10, pady=10)
        ctk.CTkEntry(info_grid, textvariable=self.vars['age'], width=200, font=self.entry_font, height=45).grid(row=1, column=1, padx=10, pady=10)
        
        # Вес и рост
        ctk.CTkLabel(info_grid, text="Вес (кг):", font=self.label_font).grid(row=1, column=2, sticky=tk.W, padx=10, pady=10)
        ctk.CTkEntry(info_grid, textvariable=self.vars['weight'], width=200, font=self.entry_font, height=45).grid(row=1, column=3, padx=10, pady=10)
        
        ctk.CTkLabel(info_grid, text="Рост (см):", font=self.label_font).grid(row=2, column=0, sticky=tk.W, padx=10, pady=10)
        ctk.CTkEntry(info_grid, textvariable=self.vars['height'], width=200, font=self.entry_font, height=45).grid(row=2, column=1, padx=10, pady=10)
        
        # Курение
        ctk.CTkLabel(info_grid, text="Курение:", font=self.label_font).grid(row=2, column=2, sticky=tk.W, padx=10, pady=10)
        ctk.CTkCheckBox(info_grid, text="Да", variable=self.vars['smoking'], font=self.label_font).grid(row=2, column=3, padx=10, pady=10)
        
        # Демо-информация (ИСПРАВЛЕНО: surface_light заменен на surface)
        demo_info = ctk.CTkFrame(main_frame, corner_radius=15, fg_color=COLORS["surface"], border_width=1, border_color=COLORS["border"])
        demo_info.pack(fill=tk.X, padx=15, pady=15)
        
        ctk.CTkLabel(
            demo_info,
            text="ℹ️ ДЕМО-РЕЖИМ\nВ данной версии доступны только базовые показатели (возраст, вес, рост, симптомы).\nЛабораторные анализы и полная диагностика доступны в полной версии программы.",
            font=ctk.CTkFont(size=15),
            text_color=COLORS["text_secondary"],
            justify="left"
        ).pack(pady=15, padx=20)
    
    def create_symptoms_tab(self):
        """Вкладка с симптомами (ограниченный набор)"""
        symptoms_frame = ctk.CTkScrollableFrame(self.tab_symptoms, fg_color=COLORS["background"])
        symptoms_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(symptoms_frame, text="🤒 Симптомы (выберите имеющиеся)", font=self.title_font, text_color=COLORS["primary"]).pack(anchor=tk.W, pady=15)
        
        ctk.CTkLabel(
            symptoms_frame,
            text="Доступен ограниченный набор симптомов для демонстрации",
            font=ctk.CTkFont(size=16),
            text_color=COLORS["text_secondary"]
        ).pack(anchor=tk.W, pady=(0, 20))
        
        # Создаем чекбоксы для симптомов
        for key, label in self.symptom_labels.items():
            var = tk.BooleanVar(value=False)
            self.symptom_vars[key] = var
            
            frame = ctk.CTkFrame(symptoms_frame, fg_color="transparent")
            frame.pack(fill=tk.X, padx=20, pady=5)
            
            ctk.CTkCheckBox(frame, text=label, variable=var, font=self.label_font, 
                          fg_color=COLORS["primary"]).pack(side=tk.LEFT, padx=10)
        
        # Кнопки управления
        btn_frame = ctk.CTkFrame(symptoms_frame, fg_color="transparent")
        btn_frame.pack(fill=tk.X, pady=20)
        
        ctk.CTkButton(btn_frame, text="✅ Выбрать все", command=self.select_all_symptoms, 
                     font=self.button_font, height=50, width=150, fg_color=COLORS["success"]).pack(side=tk.LEFT, padx=10)
        ctk.CTkButton(btn_frame, text="❌ Снять все", command=self.clear_all_symptoms, 
                     font=self.button_font, height=50, width=150, fg_color=COLORS["warning"]).pack(side=tk.LEFT, padx=10)
    
    def create_results_tab(self):
        """Вкладка с результатами"""
        results_container = ctk.CTkScrollableFrame(self.tab_results, fg_color=COLORS["background"])
        results_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        self.results_text = ctk.CTkTextbox(results_container, wrap=tk.WORD, font=ctk.CTkFont(size=16), 
                                          height=600, fg_color="white", corner_radius=15, border_width=2)
        self.results_text.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Настройка тегов
        self.results_text._textbox.tag_config("title", font=("Arial", 24, "bold"), foreground=COLORS["primary"])
        self.results_text._textbox.tag_config("section", font=("Arial", 18, "bold"), foreground=COLORS["secondary"])
        self.results_text._textbox.tag_config("warning", foreground="#C62828", font=("Arial", 16, "bold"))
        self.results_text._textbox.tag_config("high_risk", foreground="#C62828")
        self.results_text._textbox.tag_config("medium_risk", foreground="#F57C00")
        self.results_text._textbox.tag_config("normal", foreground="#2E7D32")
    
    def create_button_panel(self):
        """Панель кнопок"""
        button_frame = ctk.CTkFrame(self, height=80, fg_color="white", corner_radius=15, border_width=2)
        button_frame.pack(fill=tk.X, padx=20, pady=20)
        button_frame.pack_propagate(False)
        
        center_frame = ctk.CTkFrame(button_frame, fg_color="transparent")
        center_frame.pack(expand=True)
        
        ctk.CTkButton(center_frame, text="🔍 Диагностика", command=self.run_diagnosis, 
                     fg_color=COLORS["primary"], font=self.button_font, height=60, width=250,
                     corner_radius=15).pack(side=tk.LEFT, padx=15)
        
        ctk.CTkButton(center_frame, text="🗑 Очистить", command=self.clear_all, 
                     fg_color=COLORS["warning"], font=self.button_font, height=60, width=200,
                     corner_radius=15).pack(side=tk.LEFT, padx=15)
        
        ctk.CTkButton(center_frame, text="❌ Выход", command=self.quit, 
                     fg_color=COLORS["danger"], font=self.button_font, height=60, width=200,
                     corner_radius=15).pack(side=tk.LEFT, padx=15)
    
    def select_all_symptoms(self):
        for var in self.symptom_vars.values():
            var.set(True)
    
    def clear_all_symptoms(self):
        for var in self.symptom_vars.values():
            var.set(False)
    
    def get_patient_data(self) -> PatientData:
        """Получение данных пациента"""
        gender = Gender.MALE if self.vars['gender'].get() == "male" else Gender.FEMALE
        symptoms = [key for key, var in self.symptom_vars.items() if var.get()]
        
        return PatientData(
            full_name=self.vars['full_name'].get(),
            age=self.vars['age'].get(),
            weight_kg=self.vars['weight'].get(),
            height_cm=self.vars['height'].get(),
            gender=gender,
            smoking=self.vars['smoking'].get(),
            symptoms=symptoms
        )
    
    def run_diagnosis(self):
        """Запуск диагностики"""
        self.results_text.delete("1.0", tk.END)
        patient = self.get_patient_data()
        
        self.results_text.insert("1.0", "МЕДИЦИНСКАЯ ДИАГНОСТИКА (ДЕМО-ВЕРСИЯ)\n", "title")
        self.results_text.insert(tk.END, "="*80 + "\n\n", "title")
        
        if patient.full_name:
            self.results_text.insert(tk.END, f"👤 Пациент: {patient.full_name}\n")
        
        diagnosis_result = self.diagnostic_system.diagnose(patient)
        self.display_results(patient, diagnosis_result)
        self.tabview.set("📋 Результаты")
    
    def display_results(self, patient: PatientData, diagnosis: Dict):
        """Отображение результатов"""
        
        # Основные параметры
        self.results_text.insert(tk.END, "\n📊 БАЗОВЫЕ ПАРАМЕТРЫ:\n", "section")
        self.results_text.insert(tk.END, f"   • Возраст: {patient.age} лет\n")
        self.results_text.insert(tk.END, f"   • Пол: {'Мужской' if patient.gender == Gender.MALE else 'Женский'}\n")
        self.results_text.insert(tk.END, f"   • ИМТ: {patient.bmi:.1f} - ")
        
        if patient.bmi < 18.5:
            self.results_text.insert(tk.END, "Дефицит массы тела\n", "warning")
        elif patient.bmi < 25:
            self.results_text.insert(tk.END, "Норма\n", "normal")
        elif patient.bmi < 30:
            self.results_text.insert(tk.END, "Избыточный вес\n", "medium_risk")
        else:
            self.results_text.insert(tk.END, "Ожирение\n", "high_risk")
        
        self.results_text.insert(tk.END, f"   • Курение: {'Да' if patient.smoking else 'Нет'}\n")
        
        if patient.symptoms:
            self.results_text.insert(tk.END, f"   • Количество симптомов: {len(patient.symptoms)}\n")
        
        # Общая оценка здоровья
        health = diagnosis['general_health']
        
        self.results_text.insert(tk.END, "\n📈 ОЦЕНКА ЗДОРОВЬЯ:\n", "section")
        self.results_text.insert(tk.END, f"   {health['icon']} Общий балл: {health['score']:.0f}/100\n")
        self.results_text.insert(tk.END, f"   Статус: {health['grade']}\n")
        self.results_text.insert(tk.END, f"   ИМТ: {health['bmi_status']}\n")
        
        # Возможные заболевания
        self.results_text.insert(tk.END, "\n🏥 ВОЗМОЖНЫЕ ЗАБОЛЕВАНИЯ:\n", "section")
        
        if diagnosis['diagnoses']:
            for diag in diagnosis['diagnoses']:
                risk_tag = "high_risk" if diag['risk_level'] == "Высокий" else "medium_risk"
                self.results_text.insert(tk.END, f"   • {diag['disease']} (вероятность: {diag['probability']:.0%}, риск: {diag['risk_level']})\n", risk_tag)
        else:
            self.results_text.insert(tk.END, "   ✅ Значимых отклонений не выявлено\n")
        
        # Факторы риска
        self.results_text.insert(tk.END, "\n⚠️ ФАКТОРЫ РИСКА:\n", "warning")
        risk_factors = []
        
        if patient.smoking:
            risk_factors.append("🚬 Курение")
        if patient.bmi > 30:
            risk_factors.append("⚖️ Ожирение")
        elif patient.bmi > 27:
            risk_factors.append("⚖️ Избыточный вес")
        if patient.age > 60:
            risk_factors.append("📅 Пожилой возраст")
        
        if risk_factors:
            for rf in risk_factors:
                self.results_text.insert(tk.END, f"   • {rf}\n")
        else:
            self.results_text.insert(tk.END, "   ✅ Значимых факторов риска не выявлено\n")
        
        # Рекомендации
        self.results_text.insert(tk.END, "\n💡 РЕКОМЕНДАЦИЯ:\n", "section")
        self.results_text.insert(tk.END, f"   {health['recommendation']}\n")
        
        # Демо-предупреждение
        self.results_text.insert(tk.END, "\n" + "="*80 + "\n", "title")
        self.results_text.insert(tk.END, "⚠️  ДЕМО-ВЕРСИЯ - ОГРАНИЧЕННЫЙ ФУНКЦИОНАЛ:\n", "warning")
        self.results_text.insert(tk.END, "   • Отсутствуют лабораторные анализы\n")
        self.results_text.insert(tk.END, "   • Упрощенная диагностическая модель\n")
        self.results_text.insert(tk.END, "   • Ограниченный набор симптомов\n")
        self.results_text.insert(tk.END, "   • Для полной диагностики приобретите полную версию\n\n")
        
        self.results_text.insert(tk.END, f"📅 Отчет сгенерирован: {diagnosis['timestamp']}\n", "section")
    
    def clear_all(self):
        """Очистка всех полей"""
        self.vars['full_name'].set("")
        self.vars['age'].set(45)
        self.vars['weight'].set(78)
        self.vars['height'].set(170)
        self.vars['gender'].set("male")
        self.vars['smoking'].set(False)
        self.clear_all_symptoms()
        self.results_text.delete("1.0", tk.END)
        messagebox.showinfo("Очистка", "Все данные очищены!")

# ========== ЗАПУСК ДЕМО-ПРИЛОЖЕНИЯ ==========
if __name__ == "__main__":
    app = MedicalDiagnosisDemo()
    app.mainloop()