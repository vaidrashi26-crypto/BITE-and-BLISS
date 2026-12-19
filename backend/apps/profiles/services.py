"""
BITE & BLISS - Nutritional Mathematics & BMR Calculation Engine
Implements Mifflin-St Jeor metabolic baseline equations with condition-aware adjustments.
"""

def calculate_daily_macro_blueprint(age: int = 28, weight_kg: float = 68.0, height_cm: float = 172.0,
                                     gender: str = "female", activity_level: str = "Moderate",
                                     goals: list = None, conditions: list = None) -> dict:
    """
    Computes daily caloric budget and macronutrient split (Protein, Carbs, Fats)
    based on demographic baseline, activity multiplier, and health conditions.
    """
    goals = goals or []
    conditions = conditions or []

    # 1. Mifflin-St Jeor Baseline BMR Calculation
    if gender.lower() == "male":
        bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) + 5
    else:
        bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) - 161

    # 2. Activity Multiplier
    activity_factors = {
        "light": 1.25,
        "moderate": 1.50,
        "high": 1.75
    }
    multiplier = activity_factors.get(activity_level.lower(), 1.50)
    tdee = bmr * multiplier  # Total Daily Energy Expenditure

    # 3. Goal Caloric Calibration
    target_calories = tdee
    if "weight_loss" in goals:
        target_calories -= 350
    elif "muscle_gain" in goals:
        target_calories += 250

    target_calories = int(round(max(1300, min(3500, target_calories))))

    # 4. Macro Splits (PCOS / Diabetes / Muscle / Heart)
    # Default: 25% Protein, 40% Carbs, 35% Fats
    p_pct = 0.25
    c_pct = 0.40
    f_pct = 0.35

    if "pcos" in conditions or "diabetes_type_2" in conditions:
        # Lower glycemic carbs, higher protein & monounsaturated fats
        p_pct = 0.28
        c_pct = 0.32
        f_pct = 0.40
    elif "muscle_gain" in goals:
        p_pct = 0.30
        c_pct = 0.42
        f_pct = 0.28

    protein_g = int(round((target_calories * p_pct) / 4))
    carbs_g = int(round((target_calories * c_pct) / 4))
    fats_g = int(round((target_calories * f_pct) / 9))

    return {
        "calories": target_calories,
        "protein_g": protein_g,
        "carbs_g": carbs_g,
        "fats_g": fats_g,
        "fiber_target_g": 32 if ("pcos" in conditions or "diabetes_type_2" in conditions) else 25,
        "sodium_limit_mg": 2000 if "hypertension" in conditions else 2300,
        "bmr_kcal": int(round(bmr)),
        "tdee_kcal": int(round(tdee))
    }
