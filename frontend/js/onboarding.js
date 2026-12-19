/**
 * BITE & BLISS — 9-Step Onboarding Wizard Controller
 */

let currentStep = 1;
const totalSteps = 9;

const wizardState = {
  name: "Alex",
  age: 29,
  gender: "female",
  activity_level: "Moderate",
  goals: ["muscle_gain", "glucose_balance"],
  conditions: ["pcos"],
  allergies: ["tree_nuts", "dairy"],
  diet_style: "Mediterranean",
  cuisines: ["Indian Regional", "Mediterranean / Greek", "East Asian & Wok"],
  cooking_skill: "Intermediate Home Cook",
  meal_prep_cadence: "Daily Fresh Cooking",
  macro_targets: {
    calories: 2050,
    protein_g: 135,
    carbs_g: 180,
    fats_g: 68
  }
};

const stepTitles = [
  "Personal Baseline",
  "Primary Wellness Goals",
  "Chronic Health Conditions",
  "Safety-Critical Allergies",
  "Dietary Philosophy",
  "Palate & Cuisines",
  "Cooking Comfort Level",
  "Kitchen Rhythm & Cadence",
  "Calculated Macro Targets & Review"
];

function initOnboarding() {
  updateStepUI();
  calculateLiveMacros();
}

function updateStepUI() {
  // Hide all step sections
  for (let i = 1; i <= totalSteps; i++) {
    const pane = document.getElementById(`step-${i}`);
    if (pane) pane.classList.add("hidden");
  }

  // Show active step
  const activePane = document.getElementById(`step-${currentStep}`);
  if (activePane) activePane.classList.remove("hidden");

  // Update progress bar & label
  const percent = Math.round((currentStep / totalSteps) * 100);
  const progBar = document.getElementById("wizard-progress-bar");
  const progLabel = document.getElementById("wizard-progress-label");
  const stepLabel = document.getElementById("wizard-step-label");

  if (progBar) progBar.style.width = `${percent}%`;
  if (progLabel) progLabel.textContent = `${percent}% Complete`;
  if (stepLabel) stepLabel.textContent = `Step ${currentStep} of ${totalSteps}: ${stepTitles[currentStep - 1]}`;

  // Update Back button state
  const prevBtn = document.getElementById("wizard-prev-btn");
  if (prevBtn) {
    if (currentStep === 1) {
      prevBtn.disabled = true;
      prevBtn.classList.add("opacity-50", "cursor-not-allowed");
    } else {
      prevBtn.disabled = false;
      prevBtn.classList.remove("opacity-50", "cursor-not-allowed");
    }
  }

  // Update Next button label
  const nextBtn = document.getElementById("wizard-next-btn");
  if (nextBtn) {
    if (currentStep === totalSteps) {
      nextBtn.innerHTML = "Save Profile & Open Kitchen →";
    } else {
      nextBtn.innerHTML = "Next Step →";
    }
  }

  // If on review step, refresh summary
  if (currentStep === totalSteps) {
    renderSummaryReview();
  }
}

function nextStep() {
  saveCurrentStepData();
  if (currentStep < totalSteps) {
    currentStep++;
    updateStepUI();
    window.scrollTo({ top: 100, behavior: "smooth" });
  } else {
    finishOnboarding();
  }
}

function prevStep() {
  if (currentStep > 1) {
    currentStep--;
    updateStepUI();
    window.scrollTo({ top: 100, behavior: "smooth" });
  }
}

function skipStep() {
  nextStep();
}

function saveCurrentStepData() {
  if (currentStep === 1) {
    const nameInput = document.getElementById("ob-name");
    const ageInput = document.getElementById("ob-age");
    if (nameInput) wizardState.name = nameInput.value.trim() || "Alex";
    if (ageInput) wizardState.age = parseInt(ageInput.value) || 29;
  }
  calculateLiveMacros();
}

function calculateLiveMacros() {
  // Mifflin-St Jeor Calculation
  const age = wizardState.age || 29;
  const isFemale = wizardState.gender === "female";
  const weightKg = 68;
  const heightCm = 172;

  let bmr = (10 * weightKg) + (6.25 * heightCm) - (5 * age) + (isFemale ? -161 : 5);
  const factor = wizardState.activity_level === "High" ? 1.75 : (wizardState.activity_level === "Light" ? 1.25 : 1.5);
  let calories = Math.round(bmr * factor);

  if (wizardState.goals.includes("weight_loss")) calories -= 350;
  if (wizardState.goals.includes("muscle_gain")) calories += 250;

  calories = Math.max(1400, Math.min(3200, calories));

  let pPct = 0.28;
  let cPct = 0.35;
  let fPct = 0.37;

  if (wizardState.conditions.includes("pcos") || wizardState.conditions.includes("diabetes")) {
    pPct = 0.30;
    cPct = 0.30;
    fPct = 0.40;
  }

  const pro = Math.round((calories * pPct) / 4);
  const carbs = Math.round((calories * cPct) / 4);
  const fats = Math.round((calories * fPct) / 9);

  wizardState.macro_targets = {
    calories,
    protein_g: pro,
    carbs_g: carbs,
    fats_g: fats
  };

  const calEl = document.getElementById("macro-cal-val");
  const proEl = document.getElementById("macro-pro-val");
  const carbEl = document.getElementById("macro-carb-val");
  const fatEl = document.getElementById("macro-fat-val");

  if (calEl) calEl.textContent = calories.toLocaleString();
  if (proEl) proEl.textContent = `${pro}g`;
  if (carbEl) carbEl.textContent = `${carbs}g`;
  if (fatEl) fatEl.textContent = `${fats}g`;
}

// Option Toggles
function selectActivity(level, btn) {
  wizardState.activity_level = level;
  document.querySelectorAll(".opt-activity").forEach(b => {
    b.classList.remove("border-emerald-600", "bg-emerald-50", "dark:bg-emerald-950/40");
  });
  btn.classList.add("border-emerald-600", "bg-emerald-50", "dark:bg-emerald-950/40");
  calculateLiveMacros();
}

function toggleGoal(key, card) {
  if (wizardState.goals.includes(key)) {
    wizardState.goals = wizardState.goals.filter(g => g !== key);
    card.classList.remove("border-emerald-600", "bg-emerald-50", "dark:bg-emerald-950/40");
  } else {
    wizardState.goals.push(key);
    card.classList.add("border-emerald-600", "bg-emerald-50", "dark:bg-emerald-950/40");
  }
  calculateLiveMacros();
}

function toggleCondition(key, btn) {
  if (wizardState.conditions.includes(key)) {
    wizardState.conditions = wizardState.conditions.filter(c => c !== key);
    btn.classList.remove("border-emerald-600", "bg-emerald-50", "dark:bg-emerald-950/40");
  } else {
    wizardState.conditions.push(key);
    btn.classList.add("border-emerald-600", "bg-emerald-50", "dark:bg-emerald-950/40");
  }
  calculateLiveMacros();
}

function toggleAllergy(key, btn) {
  if (wizardState.allergies.includes(key)) {
    wizardState.allergies = wizardState.allergies.filter(a => a !== key);
    btn.classList.remove("border-red-500", "bg-red-50", "dark:bg-red-950/40", "text-red-600");
  } else {
    wizardState.allergies.push(key);
    btn.classList.add("border-red-500", "bg-red-50", "dark:bg-red-950/40", "text-red-600");
  }
}

function selectDiet(diet, btn) {
  wizardState.diet_style = diet;
  document.querySelectorAll(".diet-btn").forEach(b => {
    b.classList.remove("border-emerald-600", "bg-emerald-50", "dark:bg-emerald-950/40");
  });
  btn.classList.add("border-emerald-600", "bg-emerald-50", "dark:bg-emerald-950/40");
}

function toggleCuisine(c, btn) {
  if (wizardState.cuisines.includes(c)) {
    wizardState.cuisines = wizardState.cuisines.filter(x => x !== c);
    btn.classList.remove("border-emerald-600", "bg-emerald-50", "dark:bg-emerald-950/40");
  } else {
    wizardState.cuisines.push(c);
    btn.classList.add("border-emerald-600", "bg-emerald-50", "dark:bg-emerald-950/40");
  }
}

function selectSkill(skill, card) {
  wizardState.cooking_skill = skill;
  document.querySelectorAll(".skill-card").forEach(c => {
    c.classList.remove("border-emerald-600", "bg-emerald-50", "dark:bg-emerald-950/40");
  });
  card.classList.add("border-emerald-600", "bg-emerald-50", "dark:bg-emerald-950/40");
}

function selectCadence(cadence, card) {
  wizardState.meal_prep_cadence = cadence;
  document.querySelectorAll(".cadence-card").forEach(c => {
    c.classList.remove("border-emerald-600", "bg-emerald-50", "dark:bg-emerald-950/40");
  });
  card.classList.add("border-emerald-600", "bg-emerald-50", "dark:bg-emerald-950/40");
}

function renderSummaryReview() {
  const container = document.getElementById("review-summary-chips");
  if (!container) return;

  container.innerHTML = `
    <div class="flex flex-wrap gap-2 text-xs">
      <span class="px-3 py-1 rounded-full border bg-emerald-50 dark:bg-emerald-950/50 border-emerald-500 font-bold">
        👤 ${wizardState.name}, ${wizardState.age} (${wizardState.activity_level} Active)
      </span>
      <span class="px-3 py-1 rounded-full border bg-emerald-50 dark:bg-emerald-950/50 border-emerald-500 font-bold">
        🎯 ${wizardState.goals.join(", ") || "General Wellness"}
      </span>
      <span class="px-3 py-1 rounded-full border bg-amber-50 dark:bg-amber-950/50 border-amber-500 font-bold">
        🩺 ${wizardState.conditions.join(", ") || "None"}
      </span>
      <span class="px-3 py-1 rounded-full border bg-red-50 dark:bg-red-950/50 border-red-500 text-red-600 font-bold">
        🛡️ Allergen Guard: ${wizardState.allergies.join(", ") || "None"}
      </span>
      <span class="px-3 py-1 rounded-full border bg-stone-100 dark:bg-stone-800 font-bold">
        🥗 ${wizardState.diet_style}
      </span>
    </div>
  `;
}

async function finishOnboarding() {
  const nextBtn = document.getElementById("wizard-next-btn");
  if (nextBtn) nextBtn.innerHTML = "Saving Profile...";

  try {
    await API.updateProfile(wizardState);
  } catch (e) {
    console.error("Save profile error:", e);
  }

  // Smooth transition to kitchen
  window.location.href = "kitchen.html";
}

document.addEventListener("DOMContentLoaded", () => {
  initOnboarding();
});
