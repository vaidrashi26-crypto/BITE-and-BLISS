/**
 * BITE & BLISS — Authentication & Global App Controller
 */

// Initialize Theme
function initTheme() {
  const isDark = localStorage.getItem("bb_theme") === "dark";
  document.documentElement.classList.toggle("dark", isDark);
  updateThemeIcon(isDark);
}

function toggleTheme() {
  const isDark = document.documentElement.classList.toggle("dark");
  localStorage.setItem("bb_theme", isDark ? "dark" : "light");
  updateThemeIcon(isDark);
}

function updateThemeIcon(isDark) {
  const icon = document.getElementById("theme-btn-icon");
  if (icon) icon.textContent = isDark ? "☀️" : "🌙";
}

// Modal Controllers
function openAuthModal(mode = "login") {
  const modal = document.getElementById("auth-modal");
  if (!modal) return;
  switchAuthTab(mode);
  modal.classList.add("open");
}

function closeAuthModal() {
  const modal = document.getElementById("auth-modal");
  if (modal) modal.classList.remove("open");
}

function switchAuthTab(mode) {
  const isLogin = mode === "login";
  const loginForm = document.getElementById("auth-login-form");
  const registerForm = document.getElementById("auth-register-form");
  const tabLogin = document.getElementById("tab-login-btn");
  const tabRegister = document.getElementById("tab-register-btn");
  const modalTitle = document.getElementById("auth-modal-title");

  if (loginForm && registerForm) {
    loginForm.style.display = isLogin ? "block" : "none";
    registerForm.style.display = isLogin ? "none" : "block";
  }

  if (tabLogin && tabRegister) {
    tabLogin.className = isLogin ? "px-4 py-2 font-bold text-xs rounded-lg bg-emerald-100 dark:bg-emerald-950 text-emerald-800 dark:text-emerald-200" : "px-4 py-2 font-medium text-xs rounded-lg text-stone-500 hover:text-stone-800";
    tabRegister.className = !isLogin ? "px-4 py-2 font-bold text-xs rounded-lg bg-emerald-100 dark:bg-emerald-950 text-emerald-800 dark:text-emerald-200" : "px-4 py-2 font-medium text-xs rounded-lg text-stone-500 hover:text-stone-800";
  }

  if (modalTitle) {
    modalTitle.textContent = isLogin ? "Welcome Back to BITE & BLISS" : "Start Your Personalized Culinary Journey";
  }
}

// Submit Handlers
async function handleLoginSubmit(e) {
  e.preventDefault();
  const email = document.getElementById("login-email").value.trim();
  const password = document.getElementById("login-password").value.trim();
  const errorEl = document.getElementById("login-error");

  if (!email || !password) {
    if (errorEl) { errorEl.textContent = "Please fill in all fields."; errorEl.style.display = "block"; }
    return;
  }

  try {
    const res = await API.login(email, password);
    closeAuthModal();
    // Redirect to Kitchen page
    window.location.href = "kitchen.html";
  } catch (err) {
    if (errorEl) { errorEl.textContent = err.message || "Login failed."; errorEl.style.display = "block"; }
  }
}

async function handleRegisterSubmit(e) {
  e.preventDefault();
  const name = document.getElementById("reg-name").value.trim();
  const email = document.getElementById("reg-email").value.trim();
  const password = document.getElementById("reg-password").value.trim();
  const errorEl = document.getElementById("reg-error");

  if (!email || !password) {
    if (errorEl) { errorEl.textContent = "Please enter email and password."; errorEl.style.display = "block"; }
    return;
  }

  try {
    await API.register(email, password, name);
    closeAuthModal();
    // Redirect to 9-Step Onboarding page for new users
    window.location.href = "onboarding.html";
  } catch (err) {
    if (errorEl) { errorEl.textContent = err.message || "Registration failed."; errorEl.style.display = "block"; }
  }
}

async function handleGuestLogin() {
  await API.createGuestSession();
  closeAuthModal();
  window.location.href = "kitchen.html";
}

// Toggle Password Field Visibility
function togglePasswordVisibility(fieldId, btn) {
  const input = document.getElementById(fieldId);
  if (!input) return;
  const isPass = input.type === "password";
  input.type = isPass ? "text" : "password";
  btn.textContent = isPass ? "🙈" : "👁️";
}

document.addEventListener("DOMContentLoaded", () => {
  initTheme();
});
