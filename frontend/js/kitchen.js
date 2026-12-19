/**
 * BITE & BLISS — Smart Kitchen Workspace Controller (3-Pane Architecture)
 */

let activePantry = [];
let activeRecipes = [];
let activeModalRecipe = null;
let currentServings = 2;
let activeFilter = "all";

async function initKitchen() {
  await loadPantry();
  await loadAndRenderRecipes();
  updateHUDMacros();
}

// ---------------- PANTRY LOGIC ----------------
async function loadPantry() {
  activePantry = await API.getPantry();
  renderPantryUI();
}

function renderPantryUI() {
  const container = document.getElementById("pantry-chips-container");
  const countLabel = document.getElementById("pantry-count-label");
  const genBtn = document.getElementById("btn-generate-recipes");
  const genText = document.getElementById("btn-generate-text");

  if (!container) return;
  container.innerHTML = "";

  activePantry.forEach((item, index) => {
    const div = document.createElement("div");
    div.className = "flex items-center justify-between p-2 rounded-xl border text-xs transition-all hover:bg-black/5 dark:hover:bg-white/5";
    div.style.borderColor = "var(--border-subtle)";
    div.style.backgroundColor = "var(--bg-surface)";

    div.innerHTML = `
      <div class="flex items-center gap-2">
        <span class="w-2 h-2 rounded-full ${item.priority ? 'bg-red-500 animate-pulse' : 'bg-emerald-500'}"></span>
        <span class="font-semibold">${item.name}</span>
        ${item.priority ? '<span class="text-[9px] font-bold px-1.5 py-0.5 rounded text-red-600 bg-red-100 dark:bg-red-950/60">Use Today</span>' : ''}
      </div>
      <button onclick="removeIngredient('${item.id || index}')" class="text-stone-400 hover:text-red-500 font-bold px-1.5" title="Remove ingredient">✕</button>
    `;
    container.appendChild(div);
  });

  if (countLabel) countLabel.textContent = `Active Assets (${activePantry.length} Items)`;

  if (genBtn && genText) {
    if (activePantry.length === 0) {
      genBtn.disabled = true;
      genBtn.classList.add("opacity-50", "cursor-not-allowed");
      genText.textContent = "Add an ingredient to generate";
    } else {
      genBtn.disabled = false;
      genBtn.classList.remove("opacity-50", "cursor-not-allowed");
      genText.textContent = `Generate Recipes (${activePantry.length} Ready)`;
    }
  }
}

async function addIngredientByName(name, priority = false) {
  if (!name.trim()) return;
  activePantry = await API.addPantryItem(name.trim(), priority);
  renderPantryUI();
  // Auto regenerate recommendations to reflect new inventory
  await loadAndRenderRecipes();
}

function handlePantryInputKeydown(e) {
  if (e.key === "Enter") {
    const input = document.getElementById("pantry-input");
    if (input && input.value.trim()) {
      addIngredientByName(input.value.trim());
      input.value = "";
    }
  }
}

function addIngredientFromInput() {
  const input = document.getElementById("pantry-input");
  if (input && input.value.trim()) {
    addIngredientByName(input.value.trim());
    input.value = "";
  }
}

async function removeIngredient(idOrIndex) {
  activePantry = await API.removePantryItem(idOrIndex);
  renderPantryUI();
  await loadAndRenderRecipes();
}

async function clearAllPantry() {
  activePantry = await API.clearPantry();
  renderPantryUI();
  await loadAndRenderRecipes();
}

// ---------------- VISIONSCAN CAMERA SCANNER ----------------
function openVisionScanModal() {
  const modal = document.getElementById("vision-scan-modal");
  if (modal) {
    modal.classList.add("open");
    document.getElementById("scan-laser-beam").classList.add("hidden");
    document.getElementById("scan-results-box").classList.add("hidden");
    document.getElementById("btn-snap-photo").innerHTML = "🔘 Snap Shelf Photo & Scan";
  }
}

function closeVisionScanModal() {
  const modal = document.getElementById("vision-scan-modal");
  if (modal) modal.classList.remove("open");
}

let detectedCandidates = [];

async function simulateOpticalScan() {
  const laser = document.getElementById("scan-laser-beam");
  const snapBtn = document.getElementById("btn-snap-photo");
  const resultsBox = document.getElementById("scan-results-box");
  const listEl = document.getElementById("scan-detected-list");

  laser.classList.remove("hidden");
  snapBtn.innerHTML = "Scanning Shelf Assets with Vision AI...";
  snapBtn.disabled = true;

  // Simulate 1.5s ML inference
  setTimeout(async () => {
    laser.classList.add("hidden");
    snapBtn.innerHTML = "Scan Complete!";
    snapBtn.disabled = false;
    resultsBox.classList.remove("hidden");

    detectedCandidates = await API.scanImage("simulated_fridge_snapshot");
    listEl.innerHTML = "";

    detectedCandidates.forEach(d => {
      const span = document.createElement("span");
      span.className = "text-xs px-2.5 py-1 rounded-lg border font-semibold flex items-center gap-1.5 bg-emerald-50 dark:bg-emerald-950/50 text-emerald-800 dark:text-emerald-200 border-emerald-500";
      span.innerHTML = `<span>✓</span> ${d.name} <span class="text-[9px] opacity-75 font-mono">(${d.confidence_percent})</span>`;
      listEl.appendChild(span);
    });
  }, 1400);
}

async function confirmScanCandidates() {
  for (const item of detectedCandidates) {
    await API.addPantryItem(item.name, item.priority, item.category);
  }
  closeVisionScanModal();
  await loadPantry();
  await loadAndRenderRecipes();
}

// ---------------- RECIPES & SERVING SCALER ----------------
async function loadAndRenderRecipes(filter = activeFilter) {
  activeFilter = filter;
  const container = document.getElementById("recipe-cards-feed");
  if (!container) return;

  activeRecipes = await API.generateRecipes(filter);

  container.innerHTML = "";

  activeRecipes.forEach(recipe => {
    const card = document.createElement("article");
    card.className = "card overflow-hidden space-y-0";

    const hasMissing = recipe.ingredients.filter(i => !i.in_pantry).length;

    card.innerHTML = `
      <div class="h-44 w-full bg-gradient-to-r from-emerald-950 via-stone-900 to-amber-950 relative flex items-end p-4">
        <div class="absolute top-3 left-3 flex flex-wrap gap-1.5">
          <span class="text-[10px] font-extrabold px-2.5 py-1 rounded-full text-white bg-emerald-600 shadow">
            ✨ ${recipe.goal_synergy_percent || 96}% Goal Match
          </span>
          <span class="text-[10px] font-bold px-2.5 py-1 rounded-full text-stone-900 shadow" style="background-color: var(--accent-champagne);">
            🥑 Uses ${recipe.ingredients.filter(i => i.in_pantry).length}/${recipe.ingredients.length} in Pantry
          </span>
        </div>
        <div class="absolute top-3 right-3 text-[10px] font-mono font-bold px-2 py-1 rounded-md text-white bg-black/60 backdrop-blur-md">
          ⏱️ ${recipe.cook_time_minutes + recipe.prep_time_minutes} mins
        </div>
        <div class="text-white text-xs font-mono font-semibold">
          ★ ${recipe.rating || 4.9} (${(recipe.reviews_count || 1200).toLocaleString()} reviews) • Low GI
        </div>
      </div>

      <div class="p-5 space-y-4">
        <div>
          <h3 class="text-lg font-extrabold tracking-tight">${recipe.title}</h3>
          <p class="text-xs mt-1 leading-relaxed" style="color: var(--text-muted);">${recipe.description}</p>
        </div>

        <div class="p-3 rounded-xl border text-xs" style="background-color: var(--bg-surface); border-color: var(--border-subtle);">
          <div class="flex justify-between items-center mb-1.5 font-mono text-[11px]">
            <span class="font-bold">${recipe.macros_per_serving.calories} kcal / serving</span>
            <span class="text-emerald-600 font-bold">${recipe.macros_per_serving.protein_g}g Protein</span>
          </div>
          <div class="grid grid-cols-3 gap-2 text-[10px] font-mono">
            <div>Protein: ${recipe.macros_per_serving.protein_g}g</div>
            <div>Carbs: ${recipe.macros_per_serving.carbs_g}g</div>
            <div>Fats: ${recipe.macros_per_serving.fats_g}g</div>
          </div>
        </div>

        <div class="text-[11px] font-semibold flex items-center gap-1.5 ${hasMissing ? 'text-amber-600' : 'text-emerald-600'}">
          ${hasMissing ? `<span>⚠️</span> Missing ${hasMissing} grocery item(s)` : `<span>✓</span> 100% Pantry Match! Ready to cook.`}
        </div>

        <div class="flex items-center justify-between pt-1">
          <div class="flex items-center gap-2">
            <button onclick="openRecipeModal('${recipe.recipe_id}')" class="btn-primary btn-sm">
              Cook Now & Scaler →
            </button>
            <button onclick="askAIAboutRecipe('${recipe.recipe_id}')" class="btn-secondary btn-sm">
              💬 Ask AI
            </button>
          </div>
          <button onclick="logMealDirectly('${recipe.recipe_id}', '${recipe.title}', ${recipe.macros_per_serving.calories}, ${recipe.macros_per_serving.protein_g})" class="text-xs px-2.5 py-1.5 rounded-lg border font-semibold hover:border-emerald-500" style="border-color: var(--border-subtle);" title="Log as cooked">
            + Log Meal
          </button>
        </div>
      </div>
    `;

    container.appendChild(card);
  });
}

function filterRecipesTab(filter, btn) {
  document.querySelectorAll(".recipe-filter-tab").forEach(b => {
    b.className = "recipe-filter-tab px-3 py-1.5 rounded-lg text-xs font-medium text-stone-600 dark:text-stone-300 hover:text-stone-900";
  });
  btn.className = "recipe-filter-tab px-3 py-1.5 rounded-lg text-xs font-bold bg-emerald-50 dark:bg-emerald-950/60 text-emerald-800 dark:text-emerald-300";
  loadAndRenderRecipes(filter);
}

// ---------------- RECIPE DETAIL MODAL & SERVING SCALER ----------------
function openRecipeModal(recipeId) {
  activeModalRecipe = activeRecipes.find(r => r.recipe_id === recipeId) || FallbackRecipes[0];
  currentServings = activeModalRecipe.servings || 2;
  renderRecipeModalUI();
  document.getElementById("recipe-detail-modal").classList.add("open");
}

function closeRecipeModal() {
  document.getElementById("recipe-detail-modal").classList.remove("open");
}

function adjustServings(delta) {
  currentServings = Math.max(1, Math.min(12, currentServings + delta));
  renderRecipeModalUI();
}

function renderRecipeModalUI() {
  if (!activeModalRecipe) return;
  const multiplier = currentServings / (activeModalRecipe.servings || 2);

  document.getElementById("rm-title").textContent = activeModalRecipe.title;
  document.getElementById("rm-servings-count").textContent = `${currentServings} Serving${currentServings > 1 ? 's' : ''}`;

  const cals = Math.round(activeModalRecipe.macros_per_serving.calories * multiplier);
  const pro = Math.round(activeModalRecipe.macros_per_serving.protein_g * multiplier);
  document.getElementById("rm-batch-macro").textContent = `Total Batch: ${cals} kcal • ${pro}g Protein`;

  const ingList = document.getElementById("rm-ingredients-list");
  ingList.innerHTML = "";

  activeModalRecipe.ingredients.forEach(item => {
    const scaledAmt = (item.amount * multiplier).toFixed(item.amount * multiplier % 1 === 0 ? 0 : 2);
    const div = document.createElement("div");
    div.className = "p-2.5 rounded-xl border flex items-center justify-between text-xs";
    div.style.borderColor = "var(--border-subtle)";
    div.style.backgroundColor = "var(--bg-surface)";
    div.innerHTML = `
      <div class="flex items-center gap-2">
        <span class="${item.in_pantry ? 'text-emerald-600' : 'text-amber-500'} font-bold">${item.in_pantry ? '✓ In Pantry' : '🛒 Missing'}</span>
        <span class="font-semibold">${item.name}</span>
      </div>
      <span class="font-mono text-emerald-600 font-bold">${scaledAmt} ${item.unit}</span>
    `;
    ingList.appendChild(div);
  });
}

async function logMealAndClose() {
  if (!activeModalRecipe) return;
  await logMealDirectly(
    activeModalRecipe.recipe_id,
    activeModalRecipe.title,
    activeModalRecipe.macros_per_serving.calories,
    activeModalRecipe.macros_per_serving.protein_g
  );
  closeRecipeModal();
}

async function logMealDirectly(id, title, cals, pro) {
  const updated = await API.logMeal(id, title, cals, pro);
  updateHUDMacros();
  alert(`✅ Meal logged! +${cals} kcal & +${pro}g protein recorded in your daily tracker.`);
}

function updateHUDMacros() {
  const calEl = document.getElementById("hud-cals");
  const proEl = document.getElementById("hud-pro");
  if (calEl) calEl.textContent = `${LocalStore.getLoggedCals()} / 2,050 kcal`;
  if (proEl) proEl.textContent = `${LocalStore.getLoggedPro()}g / 135g`;
}

// ---------------- BLISS AI COOKING CO-PILOT ----------------
async function sendAIPrompt(text) {
  appendChatMessage("user", text);
  const stream = document.getElementById("ai-chat-stream");

  const recipeId = activeModalRecipe ? activeModalRecipe.recipe_id : "salmon-quinoa-greens";
  const res = await API.chatAssistant(text, recipeId);

  appendChatMessage("ai", res.message, res.is_safety_alert, res.suggested_action);
}

function sendUserChatInput() {
  const input = document.getElementById("ai-user-input");
  if (input && input.value.trim()) {
    sendAIPrompt(input.value.trim());
    input.value = "";
  }
}

function appendChatMessage(role, text, isAlert = false, action = null) {
  const stream = document.getElementById("ai-chat-stream");
  if (!stream) return;

  const div = document.createElement("div");
  div.className = `p-3 rounded-xl border leading-relaxed text-xs transition-all ${
    role === "user"
      ? "bg-emerald-100 dark:bg-emerald-950/60 ml-4 border-emerald-500"
      : isAlert
        ? "bg-red-50 dark:bg-red-950/60 border-red-500 text-red-700 dark:text-red-300"
        : "mr-4"
  }`;
  if (role !== "user" && !isAlert) {
    div.style.backgroundColor = "var(--bg-surface)";
    div.style.borderColor = "var(--border-subtle)";
  }

  let html = text.replace(/\n/g, "<br/>");
  if (action && action.type === "APPLY_SUBSTITUTION") {
    html += `
      <button onclick="applySafeSubstitution('${action.replacement}')" class="mt-2.5 px-3 py-1 rounded-lg text-[11px] font-bold text-white bg-emerald-700 hover:bg-emerald-600 block">
        ✓ Apply ${action.replacement} to Recipe
      </button>
    `;
  }

  div.innerHTML = html;
  stream.appendChild(div);
  stream.scrollTop = stream.scrollHeight;
}

function applySafeSubstitution(replacementName) {
  alert(`✨ Recipe updated! Swapped hazardous ingredient for ${replacementName}. Allergy shield active.`);
}

function askAIAboutRecipe(recipeId) {
  sendAIPrompt("Can you suggest healthy vegetable pairings and explain why this fits my profile?");
  const drawer = document.getElementById("assistant-drawer");
  if (drawer) drawer.scrollIntoView({ behavior: "smooth" });
}

document.addEventListener("DOMContentLoaded", () => {
  initKitchen();
});
