/**
 * BITE & BLISS — Famous Recipes & Community Reviews Controller
 */

let allFamousRecipes = [];
let selectedRecipeForReview = null;
let currentRatingValue = 5;

async function initReviewsPage() {
  await loadFamousRecipes();
}

async function loadFamousRecipes(diet = null, minRating = null) {
  const container = document.getElementById("famous-recipes-grid");
  if (!container) return;

  container.innerHTML = `
    <div class="col-span-full py-12 text-center text-xs" style="color: var(--text-muted);">
      Loading verified community recipes...
    </div>
  `;

  allFamousRecipes = await API.getFamousRecipes(diet, minRating);
  renderFamousRecipes(allFamousRecipes);
}

function renderFamousRecipes(recipes) {
  const container = document.getElementById("famous-recipes-grid");
  if (!container) return;

  if (recipes.length === 0) {
    container.innerHTML = `
      <div class="col-span-full py-12 text-center text-xs" style="color: var(--text-muted);">
        No recipes match this filter. Try selecting "All Recipes".
      </div>
    `;
    return;
  }

  container.innerHTML = "";

  recipes.forEach(recipe => {
    const card = document.createElement("article");
    card.className = "card overflow-hidden space-y-0 flex flex-col justify-between";

    // Format stars
    const rating = recipe.rating || 4.9;
    const reviewCount = (recipe.reviews_count || 1200).toLocaleString();
    const reviewsList = recipe.reviews || [];

    let reviewsHtml = "";
    if (reviewsList.length > 0) {
      reviewsHtml = reviewsList.slice(0, 2).map(r => `
        <div class="p-2.5 rounded-xl border text-xs space-y-1" style="background-color: var(--bg-surface); border-color: var(--border-subtle);">
          <div class="flex items-center justify-between">
            <div class="flex items-center gap-1.5 font-bold">
              <span>${r.user_avatar || '👩🏻‍🍳'}</span>
              <span>${r.user_name}</span>
              ${r.verified_cook ? '<span class="text-[9px] font-bold text-emerald-600 bg-emerald-100 dark:bg-emerald-950 px-1.5 py-0.2 rounded-full">✓ Verified Cook</span>' : ''}
            </div>
            <div class="star-rating text-[11px] font-bold">
              ★ ${r.rating}
            </div>
          </div>
          <p class="text-[11px] italic leading-relaxed" style="color: var(--text-muted);">"${r.comment}"</p>
        </div>
      `).join("");
    } else {
      reviewsHtml = `<p class="text-[11px] italic" style="color: var(--text-faint);">Be the first to review this recipe!</p>`;
    }

    card.innerHTML = `
      <!-- Visual Banner -->
      <div class="h-48 w-full bg-gradient-to-r from-emerald-950 via-stone-900 to-amber-950 relative flex items-end p-4">
        <div class="absolute top-3 left-3 flex flex-wrap gap-1.5">
          <span class="text-[11px] font-extrabold px-3 py-1 rounded-full text-stone-900 bg-amber-300 shadow flex items-center gap-1">
            <span>★</span> ${rating} (${reviewCount} Reviews)
          </span>
          <span class="text-[10px] font-bold px-2 py-1 rounded-full text-white bg-emerald-600 shadow">
            ✓ Certified Safe
          </span>
        </div>
        <div class="absolute top-3 right-3 text-[10px] font-mono font-bold px-2 py-1 rounded-md text-white bg-black/60 backdrop-blur-md">
          ⏱️ ${(recipe.prep_time_minutes || 10) + (recipe.cook_time_minutes || 10)} mins
        </div>
        <div class="text-white text-xs font-mono font-semibold">
          ${recipe.diet_tags ? recipe.diet_tags.map(t => t.replace('_', ' ').toUpperCase()).join(' • ') : 'HEALTHY • BALANCED'}
        </div>
      </div>

      <!-- Content -->
      <div class="p-6 space-y-4 flex-1 flex flex-col justify-between">
        <div class="space-y-2">
          <h3 class="text-xl font-extrabold tracking-tight">${recipe.title}</h3>
          <p class="text-xs leading-relaxed" style="color: var(--text-muted);">${recipe.description}</p>
          
          <!-- Certified Badges -->
          <div class="flex flex-wrap gap-1.5 pt-1">
            ${(recipe.condition_suitability || []).map(c => `
              <span class="badge-goal text-[10px]">🩺 ${c.replace('_', ' ').toUpperCase()} SAFE</span>
            `).join('')}
            <span class="badge-pantry text-[10px]">🥑 ${recipe.ingredients ? recipe.ingredients.length : 5} Ingredients</span>
          </div>

          <!-- Macros Strip -->
          <div class="p-2.5 rounded-xl border flex items-center justify-between text-xs font-mono" style="background-color: var(--bg-surface); border-color: var(--border-subtle);">
            <div><strong>${recipe.macros_per_serving.calories}</strong> kcal</div>
            <div class="text-emerald-600 font-bold"><strong>${recipe.macros_per_serving.protein_g}g</strong> Protein</div>
            <div><strong>${recipe.macros_per_serving.carbs_g}g</strong> Carbs</div>
            <div><strong>${recipe.macros_per_serving.fats_g}g</strong> Fats</div>
          </div>
        </div>

        <!-- Community Reviews Snippet -->
        <div class="space-y-2 pt-2 border-t" style="border-color: var(--border-subtle);">
          <div class="text-[10px] font-mono uppercase tracking-wider font-semibold" style="color: var(--text-faint);">
            Community Feedback (${reviewsList.length} shown):
          </div>
          <div class="space-y-2">
            ${reviewsHtml}
          </div>
        </div>

        <!-- Actions -->
        <div class="pt-3 border-t flex items-center justify-between gap-2" style="border-color: var(--border-subtle);">
          <button onclick="cookRecipeInKitchen('${recipe.recipe_id}')" class="btn-primary btn-sm flex-1 text-center">
            🍳 Cook in Smart Kitchen
          </button>
          <button onclick="openReviewModal('${recipe.recipe_id}')" class="btn-secondary btn-sm">
            ★ Rate
          </button>
        </div>
      </div>
    `;

    container.appendChild(card);
  });
}

function filterReviewsTab(type, btn) {
  document.querySelectorAll(".review-tab-btn").forEach(b => {
    b.className = "review-tab-btn px-3 py-1.5 rounded-lg text-xs font-medium text-stone-600 dark:text-stone-300 hover:text-stone-900";
  });
  btn.className = "review-tab-btn px-3 py-1.5 rounded-lg text-xs font-bold bg-emerald-50 dark:bg-emerald-950/60 text-emerald-800 dark:text-emerald-300";

  if (type === "all") {
    loadFamousRecipes();
  } else if (type === "top") {
    loadFamousRecipes(null, 4.9);
  } else {
    loadFamousRecipes(type);
  }
}

// "Cook in Kitchen" helper: adds ingredients to active pantry and redirects
async function cookRecipeInKitchen(recipeId) {
  const recipe = allFamousRecipes.find(r => r.recipe_id === recipeId) || FallbackRecipes[0];
  if (recipe && recipe.ingredients) {
    for (const ing of recipe.ingredients) {
      await API.addPantryItem(ing.name, false, "Produce");
    }
  }
  window.location.href = "kitchen.html";
}

// ---------------- REVIEW SUBMISSION MODAL ----------------
function openReviewModal(recipeId) {
  selectedRecipeForReview = allFamousRecipes.find(r => r.recipe_id === recipeId) || FallbackRecipes[0];
  document.getElementById("modal-review-recipe-title").textContent = `Reviewing: ${selectedRecipeForReview.title}`;
  setRatingScore(5);
  document.getElementById("review-text-input").value = "";
  document.getElementById("submit-review-modal").classList.add("open");
}

function closeReviewModal() {
  document.getElementById("submit-review-modal").classList.remove("open");
}

function setRatingScore(stars) {
  currentRatingValue = stars;
  const starBtns = document.querySelectorAll(".star-picker-btn");
  starBtns.forEach((btn, index) => {
    if (index < stars) {
      btn.textContent = "★";
      btn.style.color = "#F59E0B";
    } else {
      btn.textContent = "☆";
      btn.style.color = "#9CA3AF";
    }
  });
}

async function handleReviewSubmit(e) {
  e.preventDefault();
  if (!selectedRecipeForReview) return;

  const comment = document.getElementById("review-text-input").value.trim();
  const userName = document.getElementById("reviewer-name-input").value.trim() || "Verified Cook";
  const allergySafe = document.getElementById("review-allergy-safe").checked;

  if (!comment) {
    alert("Please enter a short comment about your cooking experience.");
    return;
  }

  const reviewPayload = {
    user_name: userName,
    user_avatar: "👩‍🍳",
    rating: currentRatingValue,
    comment,
    allergy_safe_rating: allergySafe
  };

  await API.addReview(selectedRecipeForReview.recipe_id, reviewPayload);

  // Add into local array to update display instantly
  if (!selectedRecipeForReview.reviews) selectedRecipeForReview.reviews = [];
  selectedRecipeForReview.reviews.unshift({
    review_id: "rev_" + Date.now(),
    user_name: userName,
    user_avatar: "👩‍🍳",
    rating: currentRatingValue,
    date: "Just now",
    comment,
    verified_cook: true
  });
  selectedRecipeForReview.reviews_count = (selectedRecipeForReview.reviews_count || 1200) + 1;

  closeReviewModal();
  renderFamousRecipes(allFamousRecipes);
  alert("🎉 Thank you! Your review and rating have been posted to the BITE & BLISS community.");
}

document.addEventListener("DOMContentLoaded", () => {
  initReviewsPage();
});
