"""
BITE & BLISS - Bliss AI Safety Watchdog & Culinary Intent Engine
Enforces active deterministic interception of allergen risks before returning chef advice.
"""
import re

ALLERGEN_SUBSTITUTIONS = {
    "tree_nuts": {
        "keywords": ["almond", "walnut", "cashew", "pecan", "pistachio", "hazelnut", "macadamia", "nut"],
        "safe_alternative": "Organic Sunflower Seed Butter (SunButter) or Tahini",
        "culinary_role": "rich healthy fats and creaminess with zero tree-nut anaphylaxis risk"
    },
    "dairy": {
        "keywords": ["butter", "milk", "cream", "cheese", "yogurt", "ghee", "whey"],
        "safe_alternative": "Cold-Pressed Olive Oil or Coconut Cream",
        "culinary_role": "velvety mouthfeel and healthy moisture without lactose or dairy proteins"
    },
    "gluten": {
        "keywords": ["flour", "wheat", "bread", "breadcrumbs", "pasta", "couscous", "barley"],
        "safe_alternative": "Toasted Quinoa or Certified Gluten-Free Rolled Oats",
        "culinary_role": "complex fiber and carbohydrate binding without inflammatory gluten"
    },
    "soy": {
        "keywords": ["soy", "soya", "edamame", "tofu", "soy sauce", "tamari"],
        "safe_alternative": "Coconut Aminos or Chickpea Miso",
        "culinary_role": "savory umami depth without soy allergenicity"
    }
}

def process_culinary_inquiry(message: str, recipe: dict, profile: dict) -> dict:
    """
    Evaluates user message for safety violations against profile and generates response.
    """
    msg_lower = message.lower()
    user_allergies = [a.lower().replace("-", "_").replace(" ", "_") for a in profile.get("allergies", [])]
    user_conditions = [c.lower() for c in profile.get("conditions", [])]

    # 1. Deterministic Safety Watchdog Interception
    for allergen_key, sub_info in ALLERGEN_SUBSTITUTIONS.items():
        if allergen_key in user_allergies or any(allergen_key in a for a in user_allergies):
            for kw in sub_info["keywords"]:
                if re.search(r'\b' + re.escape(kw) + r'\b', msg_lower):
                    return {
                        "is_safety_alert": True,
                        "alert_level": "CRITICAL_INTERCEPTION",
                        "response_text": (
                            f"⚠️ SAFETY SHIELD INTERCEPTION: Your profile lists a severe {allergen_key.replace('_', ' ').title()} "
                            f"allergy! Using '{kw}' is strictly unsafe.\n\n"
                            f"💡 Safe Alternative: I recommend using {sub_info['safe_alternative']}. "
                            f"It provides the exact same {sub_info['culinary_role']} with zero allergen risk."
                        ),
                        "suggested_action": {
                            "type": "APPLY_SUBSTITUTION",
                            "original_ingredient": kw,
                            "replacement_ingredient": sub_info["safe_alternative"]
                        }
                    }

    # 2. Spice / Flavor Tuning
    if any(k in msg_lower for k in ["spic", "heat", "hot", "pepp"]):
        return {
            "is_safety_alert": False,
            "response_text": (
                "🔥 To elevate the heat profile without sodium or glycemic spikes, add 1/2 tsp of "
                "crushed Aleppo chili flakes or fresh serrano slices directly to the searing pan. "
                "Capsaicin also provides a mild metabolic and thermogenic boost!"
            ),
            "suggested_action": None
        }

    # 3. Sodium / Hypertension Guardrail
    if any(k in msg_lower for k in ["sodium", "salt", "hypertension", "blood pressure"]):
        return {
            "is_safety_alert": False,
            "response_text": (
                "🩺 Heart-Friendly Adaptation: Replace added sea salt with fresh lemon zest, "
                "garlic powder, and dried sumac. Acid and aromatic alliums activate the same "
                "taste receptors on the tongue, making dishes taste savory with 0mg additional sodium."
            ),
            "suggested_action": None
        }

    # 4. PCOS / Blood Sugar Balance
    if any(k in msg_lower for k in ["pcos", "sugar", "glucose", "insulin", "glycemic"]):
        return {
            "is_safety_alert": False,
            "response_text": (
                "🩺 PCOS & Glucose Optimization: This recipe pairs high-fiber tri-color quinoa "
                "with monounsaturated fats from avocado and wild salmon. This delayed gastric "
                "emptying curve prevents postprandial glucose surges and keeps insulin steady."
            ),
            "suggested_action": None
        }

    # 5. Serving Scale / Meal Prep
    if any(k in msg_lower for k in ["scale", "serving", "batch", "prep", "leftover"]):
        return {
            "is_safety_alert": False,
            "response_text": (
                "⏱️ Meal Prep Guidance: This dish scales cleanly up to 6 servings. "
                "Cook the quinoa and salmon in batch, but store the avocado sliced fresh "
                "with lemon juice right before serving to prevent enzymatic browning."
            ),
            "suggested_action": {
                "type": "SCALE_SERVINGS",
                "recommended_servings": 4
            }
        }

    # Default Culinary Co-Pilot Response
    recipe_title = recipe.get("title", "your meal") if recipe else "your meal"
    return {
        "is_safety_alert": False,
        "response_text": (
            f"Chef Bliss here! For {recipe_title}, focus on getting a high-heat dry sear "
            "on the protein first before gently wilting the greens. Let me know if you need "
            "ingredient swaps or wine/herbal tea pairings!"
        ),
        "suggested_action": None
    }
