"""
AI Navigator module integrating Google Gemini API (google-genai) with
robust offline fallback for clinical insights, diet planning, and summary reports.
"""

import os
from typing import Dict, Any, Optional

try:
    from google import genai
    from google.genai import types
    HAS_GENAI_LIB = True
except ImportError:
    HAS_GENAI_LIB = False


def _get_gemini_client(api_key: Optional[str] = None):
    """Initialize GenAI client if library and API key are present."""
    key = api_key or os.environ.get("GEMINI_API_KEY")
    if HAS_GENAI_LIB and key and len(key.strip()) > 5:
        try:
            return genai.Client(api_key=key.strip())
        except Exception:
            return None
    return None


def generate_clinical_assessment(
    profile: Dict[str, Any],
    clinical_eval: Dict[str, Any],
    ml_eval: Dict[str, Any],
    api_key: Optional[str] = None
) -> str:
    """
    Generate an AI-powered clinical assessment of the patient's diabetic risk.
    """
    client = _get_gemini_client(api_key)
    
    prompt = f"""
You are an expert Endocrinologist and Clinical AI Navigator for Diabetes Care.
Provide a clear, compassionate, and evidence-based assessment for the following patient:

PATIENT METRICS:
- Age: {profile.get('age')} years | Gender: {profile.get('gender')}
- BMI: {profile.get('bmi')} ({profile.get('bmi_category')})
- Family History of Diabetes: {'Yes' if profile.get('family_history') else 'No'}
- Physical Activity: {profile.get('activity_level')}
- High Blood Pressure: {'Yes' if profile.get('hypertension') else 'No'}

LAB BIOMARKERS & SYMPTOMS:
- Fasting Glucose: {profile.get('fasting_glucose')} mg/dL
- Random/Post-prandial Glucose: {profile.get('random_glucose')} mg/dL
- HbA1c: {profile.get('hba1c')}%
- Active Symptoms ({clinical_eval.get('symptoms_eval', {}).get('count', 0)}): {', '.join(clinical_eval.get('symptoms_eval', {}).get('active_symptoms', [])) or 'None reported'}

PREDICTION RESULTS:
- Clinical Risk Level: {clinical_eval.get('risk_level')}
- Clinical Score: {clinical_eval.get('risk_score')}/100
- ML Classifier Probability: {ml_eval.get('ml_probability')}%

FORMAT YOUR RESPONSE IN CLEAR MARKDOWN WITH THE FOLLOWING SECTIONS:
1. **Executive Risk Overview**: Clear diagnosis/risk explanation without causing unnecessary panic.
2. **Symptom & Biomarker Correlation**: Explain how their reported symptoms and glucose levels relate to insulin sensitivity.
3. **Key Risk Drivers**: Highlight the primary factors driving their score.
4. **Questions for Your Doctor**: 4 actionable questions for their next medical visit.
5. **Urgent Red Flags**: Symptoms that require emergency medical care.

Keep tone professional, encouraging, and medical-grade. Include a disclaimer.
"""

    if client:
        try:
            # Models: gemini-2.5-flash or gemini-2.0-flash
            for model_id in ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash"]:
                try:
                    response = client.models.generate_content(
                        model=model_id,
                        contents=prompt
                    )
                    if response and response.text:
                        return response.text
                except Exception:
                    continue
        except Exception as e:
            pass

    # Deterministic Clinical Fallback Narrative
    return _generate_fallback_assessment(profile, clinical_eval, ml_eval)


def _generate_fallback_assessment(profile: Dict[str, Any], clinical_eval: Dict[str, Any], ml_eval: Dict[str, Any]) -> str:
    """Offline rule-based clinical response generator."""
    risk_level = clinical_eval.get('risk_level', 'Low Risk')
    score = clinical_eval.get('risk_score', 0)
    ml_prob = ml_eval.get('ml_probability', 0)
    symptoms = clinical_eval.get('symptoms_eval', {}).get('active_symptoms', [])
    
    text = f"### 🩺 Clinical Risk Assessment (Deterministic Engine)\n\n"
    text += f"**Overall Status:** `{risk_level}` (Clinical Score: **{score}/100**, ML Model Probability: **{ml_prob}%**)\n\n"
    
    if "High Risk" in risk_level:
        text += "#### 1. Executive Risk Overview\n"
        text += "Your evaluation indicates a **High Risk** or potential presence of impaired glucose regulation / diabetes. "
        text += "Elevated blood glucose readings alongside reported symptoms suggest that your body may be struggling with insulin resistance or inadequate insulin production.\n\n"
    elif "Moderate Risk" in risk_level:
        text += "#### 1. Executive Risk Overview\n"
        text += "Your evaluation indicates **Moderate Risk**, consistent with pre-diabetes. "
        text += "Pre-diabetes is a critical window of opportunity where early dietary and lifestyle adjustments can prevent progression to type 2 diabetes.\n\n"
    else:
        text += "#### 1. Executive Risk Overview\n"
        text += "Your evaluation indicates **Low Risk** for diabetes at this time. Your glucose biomarkers and metabolic profile are generally favorable.\n\n"
        
    text += "#### 2. Symptom & Biomarker Correlation\n"
    if symptoms:
        text += f"- **Reported Symptoms ({len(symptoms)}):** {', '.join(symptoms)}.\n"
        text += "- *Clinical Context:* Symptoms like excessive thirst and frequent urination occur when blood glucose exceeds the renal threshold (~180 mg/dL), forcing the kidneys to excrete excess sugar in urine.\n\n"
    else:
        text += "- No significant acute diabetic symptoms reported.\n\n"
        
    text += "#### 3. Key Risk Factors Identified\n"
    for factor in clinical_eval.get('risk_factors', []):
        text += f"- ⚠️ {factor}\n"
    if not clinical_eval.get('risk_factors'):
        text += "- No major high-risk markers identified.\n"
        
    text += "\n#### 4. Questions for Your Doctor\n"
    text += "1. *'Should I undergo a formal 8-hour Fasting Plasma Glucose or Oral Glucose Tolerance Test (OGTT)?'*\n"
    text += "2. *'What is my recommended target HbA1c level?'*\n"
    text += "3. *'Would consulting a registered dietitian for a low-glycemic meal plan be beneficial?'*\n"
    text += "4. *'Are there any secondary cardiovascular checks (lipid panel, blood pressure) I should schedule?'*\n\n"
    
    text += "#### 5. 🚨 Urgent Red Flag Symptoms\n"
    text += "Seek emergency care immediately if you experience severe shortness of breath, confusion, fruity-smelling breath, persistent vomiting, or blood glucose > 300 mg/dL."
    
    return text


def generate_personalized_diet_plan(
    profile: Dict[str, Any],
    clinical_eval: Dict[str, Any],
    diet_preference: str = "Omnivore / Balanced",
    api_key: Optional[str] = None
) -> str:
    """
    Generate an AI-customized diabetic diet & nutrition protocol based on user preference.
    """
    client = _get_gemini_client(api_key)
    
    prompt = f"""
You are an expert Clinical Dietitian specializing in Diabetic Nutrition and Metabolic Health.
Create a detailed, highly structured personalized diet and meal plan for a patient with:

PATIENT PROFILE:
- Risk Level: {clinical_eval.get('risk_level')}
- BMI: {profile.get('bmi')} ({profile.get('bmi_category')})
- Dietary Preference / Cuisine: {diet_preference}
- Physical Activity: {profile.get('activity_level')}

REQUIREMENTS & STRUCTURE:
1. **Nutritional Strategy & Macro Targets**: Carbohydrate limit (low glycemic index), protein, healthy fats, fiber intake.
2. **Full Daily Meal Plan**:
   - **Breakfast**: Exact meal description with portion guidance.
   - **Mid-Morning Snack**: Low-GI snack.
   - **Lunch**: Balanced low-carb plate layout.
   - **Evening Snack**: Nutrient-dense option.
   - **Dinner**: Light, high-protein meal.
3. **Foods to Prioritize (Green Light)**: List 6 optimal foods.
4. **Foods to Avoid or Limit (Red Light)**: List 6 high-GI or refined items to eliminate.
5. **Hydration & Physical Exercise Protocol**: Daily water intake and exercise recommendations (e.g. post-meal walks).

Ensure meals match the requested dietary preference ({diet_preference}).
Use markdown tables and bullet points for high readability.
"""

    if client:
        try:
            for model_id in ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash"]:
                try:
                    response = client.models.generate_content(
                        model=model_id,
                        contents=prompt
                    )
                    if response and response.text:
                        return response.text
                except Exception:
                    continue
        except Exception:
            pass

    return _generate_fallback_diet_plan(profile, clinical_eval, diet_preference)


def _generate_fallback_diet_plan(profile: Dict[str, Any], clinical_eval: Dict[str, Any], diet_preference: str) -> str:
    """Offline rule-based diet plan generator tailored to preference."""
    risk_level = clinical_eval.get('risk_level', 'Moderate Risk')
    
    text = f"### 🥗 Personalized Diabetic Diet Protocol ({diet_preference})\n\n"
    text += f"**Target Goal:** Glycemic control, insulin sensitivity optimization, and weight management for **{risk_level}** status.\n\n"
    
    text += "#### 📊 Macro & Glycemic Targets\n"
    text += "| Nutrient | Daily Allocation | Key Guideline |\n"
    text += "|---|---|---|\n"
    text += "| **Carbohydrates** | 35-45% of total calories | Focus strictly on Low-GI (< 55) complex carbs |\n"
    text += "| **Protein** | 25-30% of total calories | Lean poultry, fish, tofu, legumes, egg whites |\n"
    text += "| **Healthy Fats** | 25-30% of total calories | Extra virgin olive oil, avocado, almonds, walnuts |\n"
    text += "| **Dietary Fiber** | 30-40 grams / day | Soluble fiber to slow glucose absorption |\n\n"
    
    text += "#### 🍽️ 1-Day Structured Sample Meal Plan\n"
    
    if "Vegetarian" in diet_preference or "Vegan" in diet_preference:
        text += "- 🥣 **Breakfast (8:00 AM):** Steel-cut oats cooked in almond milk with 1 tbsp chia seeds, cinnamon, and 5 crushed walnuts.\n"
        text += "- 🍏 **Mid-Morning Snack (11:00 AM):** 1 small green apple sliced with 1 tbsp unsweetened almond butter.\n"
        text += "- 🥗 **Lunch (1:30 PM):** High-protein quinoas and chickpea salad with cucumber, bell peppers, extra virgin olive oil, and lemon dressing.\n"
        text += "- ☕ **Evening Snack (5:00 PM):** Roasted chana (chickpeas) or Greek yogurt (unsweetened) with pumpkin seeds.\n"
        text += "- 🍲 **Dinner (8:00 PM):** Tofu and mixed vegetable stir-fry (broccoli, spinach, zucchini) with a small portion of brown rice or millet roti.\n\n"
    elif "South Asian" in diet_preference:
        text += "- 🥣 **Breakfast (8:00 AM):** Vegetable Moong Dal Chilla (savory pancake) with mint chutney or 2 boiled eggs with spinach.\n"
        text += "- 🍏 **Mid-Morning Snack (11:00 AM):** Handful of soaked almonds and walnuts + 1 cup green tea.\n"
        text += "- 🥗 **Lunch (1:30 PM):** 1 Multi-grain/Ragi Roti + 1 bowl Palak Paneer / Chicken Curry + 1 large bowl cucumber salad.\n"
        text += "- ☕ **Evening Snack (5:00 PM):** Roasted Makhana (foxnuts) seasoned with turmeric and black pepper.\n"
        text += "- 🍲 **Dinner (8:00 PM):** Grilled fish or Paneer tikka with steamed broccoli and dal soup.\n\n"
    else:
        # Balanced Omnivore
        text += "- 🥣 **Breakfast (8:00 AM):** 2 poached eggs with sauteed spinach and 1 slice of whole-grain sourdough toast.\n"
        text += "- 🍏 **Mid-Morning Snack (11:00 AM):** 1/2 cup fresh blueberries with 10 raw almonds.\n"
        text += "- 🥗 **Lunch (1:30 PM):** Grilled chicken breast bowl over mixed greens, avocado, quinoa, and olive oil vinaigrette.\n"
        text += "- ☕ **Evening Snack (5:00 PM):** Celery sticks with 2 tbsp hummus.\n"
        text += "- 🍲 **Dinner (8:00 PM):** Baked salmon fillet with asparagus and wild rice.\n\n"
        
    text += "#### ✅ Foods to Prioritize (Low Glycemic Index)\n"
    text += "- Non-starchy vegetables (spinach, kale, broccoli, cauliflower, bell peppers)\n"
    text += "- Berries (blueberries, strawberries, raspberries)\n"
    text += "- Healthy legumes (lentils, chickpeas, black beans)\n"
    text += "- Nuts & Seeds (chia seeds, flaxseeds, walnuts, almonds)\n"
    text += "- Lean proteins (salmon, chicken breast, tofu, eggs)\n"
    text += "- Healthy oils (extra virgin olive oil, avocado oil)\n\n"

    text += "#### 🚫 Foods to Eliminate / Strictly Limit\n"
    text += "- Sugary beverages, sodas, packaged fruit juices\n"
    text += "- Refined white bread, white rice, pasta, pastries\n"
    text += "- Deep-fried snacks and trans-fats\n"
    text += "- Ultra-processed junk food and refined sugar\n\n"

    text += "#### 🏃 Activity & Lifestyle Guidelines\n"
    text += "- **Post-Meal Walking:** Take a 10-15 minute moderate walk immediately after lunch and dinner to reduce postprandial glucose spikes.\n"
    text += "- **Hydration:** Drink at least 2.5 - 3.0 Liters of water daily."
    
    return text


def generate_patient_summary(
    profile: Dict[str, Any],
    clinical_eval: Dict[str, Any],
    diet_plan: str,
    api_key: Optional[str] = None
) -> str:
    """
    Generate executive patient summary digest.
    """
    client = _get_gemini_client(api_key)
    
    prompt = f"""
Summarize the following diabetic screening results into a 1-page Executive Patient Summary:
- Patient Age: {profile.get('age')}, BMI: {profile.get('bmi')}, Fasting Glucose: {profile.get('fasting_glucose')} mg/dL, HbA1c: {profile.get('hba1c')}%
- Risk Status: {clinical_eval.get('risk_level')} (Score: {clinical_eval.get('risk_score')}/100)

Provide:
1. Executive Summary Paragraph
2. Top 3 Actionable Next Steps
3. Physician Consultation Readiness Summary
"""

    if client:
        try:
            for model_id in ["gemini-2.5-flash", "gemini-2.0-flash"]:
                try:
                    response = client.models.generate_content(
                        model=model_id,
                        contents=prompt
                    )
                    if response and response.text:
                        return response.text
                except Exception:
                    continue
        except Exception:
            pass

    return f"""### 📋 Executive Patient Summary Digest

**Patient Profile:** {profile.get('age')} Y/O | BMI: {profile.get('bmi')} ({profile.get('bmi_category')})  
**Assessed Risk Level:** {clinical_eval.get('risk_level')} (Score: {clinical_eval.get('risk_score')}/100)  

**Key Biomarker Snapshot:**
- Fasting Glucose: {profile.get('fasting_glucose', 'Not provided')} mg/dL
- Random Glucose: {profile.get('random_glucose', 'Not provided')} mg/dL
- HbA1c: {profile.get('hba1c', 'Not provided')}%

**Top 3 Immediate Action Items:**
1. Schedule a formal diagnostic blood test (Fasting Glucose / HbA1c) with your doctor.
2. Implement the low-glycemic index meal plan outlined in your customized diet section.
3. Incorporate 15-minute walks after meals to enhance insulin sensitivity.
"""
