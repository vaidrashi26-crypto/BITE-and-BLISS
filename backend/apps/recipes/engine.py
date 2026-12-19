"""
BITE & BLISS - AI Recipe Recommendation & Safety Synthesis Engine
Evaluates pantry assets, enforces permanent allergen exclusion, calculates pantry match %,
and scales recipe portions.
"""
import re

def normalize_text(text: str) -> str:
    return re.sub(r'[^a-z0-9]', '', text.lower())

def ingredient_matches(pantry_name: str, recipe_name: str) -> bool:
    """Fuzzy check if a pantry item satisfies a recipe requirement."""
    p_norm = normalize_text(pantry_name)
    r_norm = normalize_text(recipe_name)
    return p_norm in r_norm or r_norm in p_norm

def evaluate_and_rank_recipes(all_recipes: list, pantry_items: list, profile: dict) -> list:
    """
    Filters and ranks recipes:
    1. STRICT SAFETY EXCLUSION: If any recipe allergen matches user's allergy, drop completely.
    2. PANTRY MATCH: Compute % of required ingredients found in user's active pantry.
    3. FOOD WASTE BOOST: Recipes that use expiring pantry items rank higher.
    4. CONDITION FIT: Boost recipes matching user's chronic conditions (PCOS, Hypertension).
    """
    user_allergies = [normalize_text(a) for a in profile.get("allergies", [])]
    user_conditions = [c.lower() for c in profile.get("conditions", [])]
    user_pantry_names = [i.get("name", "") for i in pantry_items]
    priority_pantry_names = [i.get("name", "") for i in pantry_items if i.get("priority")]

    ranked = []

    for recipe in all_recipes:
        recipe_allergens = [normalize_text(a) for a in recipe.get("allergens", [])]
        
        # 1. Safety Guardrail Check
        has_allergen_conflict = any(a in user_allergies for a in recipe_allergens)
        if has_allergen_conflict:
            continue  # Permanently excluded

        # 2. Pantry Match Evaluation
        required_ingredients = recipe.get("ingredients", [])
        total_req = len(required_ingredients)
        matched_count = 0
        enriched_ingredients = []
        missing_items = []

        for req in required_ingredients:
            req_name = req.get("name", "")
            is_matched = any(ingredient_matches(p_name, req_name) for p_name in user_pantry_names)
            if is_matched:
                matched_count += 1
                enriched_ingredients.append({**req, "in_pantry": True})
            else:
                missing_items.append(req_name)
                enriched_ingredients.append({**req, "in_pantry": False})

        match_score = (matched_count / total_req) if total_req > 0 else 0

        # 3. Food Waste Prioritization Check
        uses_priority_item = any(
            any(ingredient_matches(pri_name, req.get("name", "")) for pri_name in priority_pantry_names)
            for req in required_ingredients
        )

        # 4. Condition Synergy Evaluation
        condition_matches = [
            c for c in recipe.get("condition_suitability", [])
            if c.lower() in user_conditions
        ]

        # Calculate synthesis synergy percentage
        synergy_score = int(round((match_score * 0.6 + (0.2 if condition_matches else 0.05) + (0.2 if uses_priority_item else 0.1)) * 100))
        synergy_score = min(99, max(60, synergy_score))

        ranked.append({
            **recipe,
            "ingredients": enriched_ingredients,
            "pantry_match_count": matched_count,
            "total_ingredients_count": total_req,
            "pantry_match_percentage": int(round(match_score * 100)),
            "missing_ingredients": missing_items,
            "uses_expiring_item": uses_priority_item,
            "goal_synergy_percent": synergy_score,
            "allergy_safe": True
        })

    # Sort descending by synergy and pantry match
    return sorted(ranked, key=lambda x: (x["goal_synergy_percent"], x["pantry_match_count"]), reverse=True)


def scale_recipe_servings(recipe: dict, new_servings: int) -> dict:
    """Scales recipe ingredients and macro totals to new serving count."""
    base_servings = recipe.get("servings", 2)
    multiplier = new_servings / base_servings

    scaled_ingredients = []
    for ing in recipe.get("ingredients", []):
        base_amt = ing.get("amount", 1.0)
        scaled_amt = round(base_amt * multiplier, 2)
        if scaled_amt.is_integer():
            scaled_amt = int(scaled_amt)
        scaled_ingredients.append({
            **ing,
            "amount": scaled_amt
        })

    base_macros = recipe.get("macros_per_serving", {})
    return {
        **recipe,
        "servings": new_servings,
        "ingredients": scaled_ingredients,
        "macros_per_serving": base_macros,
        "total_batch_macros": {
            "calories": int(round(base_macros.get("calories", 0) * new_servings)),
            "protein_g": int(round(base_macros.get("protein_g", 0) * new_servings)),
            "carbs_g": int(round(base_macros.get("carbs_g", 0) * new_servings)),
            "fats_g": int(round(base_macros.get("fats_g", 0) * new_servings)),
        }
    }
