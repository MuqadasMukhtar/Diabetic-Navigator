"""
Clinical intelligence engine for ADA diabetes risk guidelines, BMI calculation, 
and symptom evaluation.
"""

from typing import Dict, Any, Tuple, List

def calculate_bmi(weight_kg: float, height_cm: float) -> Tuple[float, str]:
    """Calculate BMI and determine WHO weight category."""
    if height_cm <= 0 or weight_kg <= 0:
        return 0.0, "Invalid inputs"
    
    height_m = height_cm / 100.0
    bmi = weight_kg / (height_m ** 2)
    bmi_round = round(bmi, 1)

    if bmi_round < 18.5:
        category = "Underweight"
    elif 18.5 <= bmi_round <= 24.9:
        category = "Normal weight"
    elif 25.0 <= bmi_round <= 29.9:
        category = "Overweight"
    elif 30.0 <= bmi_round <= 34.9:
        category = "Obese (Class I)"
    elif 35.0 <= bmi_round <= 39.9:
        category = "Obese (Class II)"
    else:
        category = "Obese (Class III - Severe)"
        
    return bmi_round, category


def classify_fasting_glucose(glucose_mg_dl: float) -> Tuple[str, str, str]:
    """
    Classify Fasting Blood Glucose based on ADA Guidelines.
    Returns: (Category, Status Level, Description)
    """
    if glucose_mg_dl <= 0:
        return "Not Provided", "info", "Glucose value not specified."
    elif glucose_mg_dl < 70:
        return "Hypoglycemic (< 70 mg/dL)", "warning", "Abnormally low blood sugar level. Requires immediate medical attention."
    elif 70 <= glucose_mg_dl <= 99:
        return "Normal (70 - 99 mg/dL)", "success", "Fasting blood sugar is in the healthy optimal range."
    elif 100 <= glucose_mg_dl <= 125:
        return "Pre-Diabetes / Impaired Fasting (100 - 125 mg/dL)", "warning", "Elevated fasting blood sugar indicating pre-diabetes risk."
    else:
        return "Diabetic Range (>= 126 mg/dL)", "danger", "Fasting blood sugar is in the diabetes diagnostic threshold."


def classify_random_glucose(glucose_mg_dl: float) -> Tuple[str, str, str]:
    """
    Classify Post-Prandial or Random Blood Glucose based on ADA Guidelines.
    Returns: (Category, Status Level, Description)
    """
    if glucose_mg_dl <= 0:
        return "Not Provided", "info", "Glucose value not specified."
    elif glucose_mg_dl < 140:
        return "Normal (< 140 mg/dL)", "success", "Post-prandial / random blood sugar is in the normal range."
    elif 140 <= glucose_mg_dl <= 199:
        return "Pre-Diabetes / Impaired Tolerance (140 - 199 mg/dL)", "warning", "Elevated post-meal blood sugar indicating pre-diabetes."
    else:
        return "Diabetic Range (>= 200 mg/dL)", "danger", "Random/Post-prandial blood sugar meets diabetes diagnostic threshold."


def classify_hba1c(hba1c_percent: float) -> Tuple[str, str, str]:
    """
    Classify HbA1c percentage based on ADA Guidelines.
    Returns: (Category, Status Level, Description)
    """
    if hba1c_percent <= 0:
        return "Not Provided", "info", "HbA1c value not specified."
    elif hba1c_percent < 5.7:
        return f"Normal ({hba1c_percent}%)", "success", "HbA1c average blood sugar over past 3 months is normal (< 5.7%)."
    elif 5.7 <= hba1c_percent <= 6.4:
        return f"Pre-Diabetes ({hba1c_percent}%)", "warning", "HbA1c shows pre-diabetic elevated blood glucose trend (5.7% - 6.4%)."
    else:
        return f"Diabetic Range ({hba1c_percent}%)", "danger", "HbA1c is >= 6.5%, meeting the diagnostic criteria for diabetes."


def evaluate_symptoms(symptoms: Dict[str, bool]) -> Dict[str, Any]:
    """
    Evaluate symptoms dictionary.
    Returns score, severity level, and key detected symptoms list.
    """
    symptom_weights = {
        "increased_thirst": 3.0,       # Polydipsia (High specificity)
        "frequent_urination": 3.0,     # Polyuria (High specificity)
        "unexplained_weight_loss": 3.0, # High clinical indicator
        "extreme_hunger": 2.0,         # Polyphagia
        "constant_fatigue": 1.5,
        "blurry_vision": 2.0,
        "slow_healing_wounds": 2.0,
        "tingling_numbness": 2.0
    }
    
    symptom_names = {
        "increased_thirst": "Excessive Thirst (Polydipsia)",
        "frequent_urination": "Frequent Urination (Polyuria)",
        "unexplained_weight_loss": "Unexplained Weight Loss",
        "extreme_hunger": "Extreme Hunger (Polyphagia)",
        "constant_fatigue": "Chronic Fatigue & Lethargy",
        "blurry_vision": "Blurry or Hazy Vision",
        "slow_healing_wounds": "Slow-Healing Cuts / Sores",
        "tingling_numbness": "Tingling or Numbness in Hands/Feet"
    }

    score = 0.0
    active_symptoms = []
    
    for key, is_present in symptoms.items():
        if is_present and key in symptom_weights:
            score += symptom_weights[key]
            active_symptoms.append(symptom_names.get(key, key))
            
    max_possible_score = sum(symptom_weights.values()) # 18.5
    
    if score == 0:
        severity = "None"
    elif score <= 4.0:
        severity = "Mild"
    elif score <= 8.5:
        severity = "Moderate"
    else:
        severity = "High / Severe"

    return {
        "score": score,
        "max_score": max_possible_score,
        "severity": severity,
        "active_symptoms": active_symptoms,
        "count": len(active_symptoms)
    }


def compute_clinical_risk_score(
    age: int,
    bmi: float,
    family_history: bool,
    hypertension: bool,
    physical_activity: str,
    symptoms_eval: Dict[str, Any],
    fasting_glucose: float = 0.0,
    random_glucose: float = 0.0,
    hba1c: float = 0.0
) -> Dict[str, Any]:
    """
    Combines clinical guidelines (ADA risk factors + glucose biomarkers + symptoms)
    into a comprehensive diabetic risk assessment score (0 to 100%).
    """
    points = 0.0
    max_points = 100.0
    risk_factors = []
    
    # 1. Age Factor (max 15 pts)
    if age >= 65:
        points += 15
        risk_factors.append("Age >= 65 years (higher risk factor)")
    elif age >= 45:
        points += 10
        risk_factors.append("Age 45-64 years (moderate age risk factor)")
    elif age >= 35:
        points += 5
        
    # 2. BMI Factor (max 20 pts)
    if bmi >= 35.0:
        points += 20
        risk_factors.append(f"Severe Obesity (BMI: {bmi})")
    elif bmi >= 30.0:
        points += 15
        risk_factors.append(f"Obesity (BMI: {bmi})")
    elif bmi >= 25.0:
        points += 8
        risk_factors.append(f"Overweight (BMI: {bmi})")
        
    # 3. Family History (max 10 pts)
    if family_history:
        points += 10
        risk_factors.append("First-degree relative family history of diabetes")
        
    # 4. Hypertension (max 5 pts)
    if hypertension:
        points += 5
        risk_factors.append("High blood pressure / Hypertension")
        
    # 5. Physical Activity (max 5 pts)
    if physical_activity == "Sedentary (Little or no exercise)":
        points += 5
        risk_factors.append("Sedentary lifestyle")
        
    # 6. Symptoms Score (max 20 pts)
    symptom_pts = min(20.0, (symptoms_eval["score"] / symptoms_eval["max_score"]) * 20.0)
    points += symptom_pts
    if symptoms_eval["count"] > 0:
        risk_factors.append(f"{symptoms_eval['count']} active diabetes symptom(s) reported")
        
    # 7. Glucose Lab Biomarkers (max 25 pts) - Primary Clinical Indicator
    glucose_points = 0.0
    lab_evaluated = False
    
    if fasting_glucose > 0:
        lab_evaluated = True
        if fasting_glucose >= 126:
            glucose_points = max(glucose_points, 25.0)
            risk_factors.append(f"Fasting Glucose {fasting_glucose} mg/dL is in diabetic range (>= 126 mg/dL)")
        elif fasting_glucose >= 100:
            glucose_points = max(glucose_points, 15.0)
            risk_factors.append(f"Fasting Glucose {fasting_glucose} mg/dL shows pre-diabetes (100-125 mg/dL)")
            
    if random_glucose > 0:
        lab_evaluated = True
        if random_glucose >= 200:
            glucose_points = max(glucose_points, 25.0)
            risk_factors.append(f"Random/Post-prandial Glucose {random_glucose} mg/dL is in diabetic range (>= 200 mg/dL)")
        elif random_glucose >= 140:
            glucose_points = max(glucose_points, 15.0)
            risk_factors.append(f"Random Glucose {random_glucose} mg/dL shows pre-diabetes (140-199 mg/dL)")

    if hba1c > 0:
        lab_evaluated = True
        if hba1c >= 6.5:
            glucose_points = max(glucose_points, 25.0)
            risk_factors.append(f"HbA1c {hba1c}% meets diabetic threshold (>= 6.5%)")
        elif hba1c >= 5.7:
            glucose_points = max(glucose_points, 15.0)
            risk_factors.append(f"HbA1c {hba1c}% shows pre-diabetes threshold (5.7%-6.4%)")

    points += glucose_points
    
    # Calculate Final Probability / Score
    final_risk_score = min(100.0, round(points, 1))

    # Determine Risk Status Level
    # High rule: If glucose is in diabetic range OR risk score >= 55
    if (fasting_glucose >= 126 or random_glucose >= 200 or hba1c >= 6.5) or final_risk_score >= 55.0:
        risk_level = "High Risk / Potential Diabetes"
        badge_color = "danger"
        recommendation = "High likelihood of diabetes or significant glycemic dysregulation. Prompt medical consultation and formal clinical lab testing (Fasting plasma glucose / HbA1c) are strongly advised."
    elif (fasting_glucose >= 100 or random_glucose >= 140 or hba1c >= 5.7) or final_risk_score >= 30.0:
        risk_level = "Moderate Risk / Pre-Diabetes Candidate"
        badge_color = "warning"
        recommendation = "Elevated risk or signs of pre-diabetes. Lifestyle interventions (low glycemic index diet, daily exercise, weight management) can halt progression to type 2 diabetes."
    else:
        risk_level = "Low Risk"
        badge_color = "success"
        recommendation = "Current metrics and symptoms indicate low risk for diabetes. Maintain a balanced diet, stay physically active, and undergo routine health checkups."

    return {
        "risk_score": final_risk_score,
        "risk_level": risk_level,
        "badge_color": badge_color,
        "recommendation": recommendation,
        "risk_factors": risk_factors,
        "lab_evaluated": lab_evaluated
    }
