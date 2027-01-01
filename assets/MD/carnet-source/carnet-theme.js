/* Mirror the academic site's explicit light/dark theme, not OS preference. */
(() => {
  const root = document.documentElement;
  let mode = "light";
  try { if (localStorage.getItem("theme") === "dark") mode = "dark"; } catch (_) {}
  root.dataset.theme = mode;
  document.addEventListener("DOMContentLoaded", () => {
    const button = document.querySelector(".theme-toggle");
    if (!button) return;
    const fr = root.lang === "fr";
    function sync() {
      const dark = root.dataset.theme === "dark";
      button.textContent = dark ? (fr ? "☀ Clair" : "☀ Light") : (fr ? "☾ Sombre" : "☾ Dark");
      button.setAttribute("aria-label", dark ? (fr ? "Activer le thème clair" : "Switch to light theme") : (fr ? "Activer le thème sombre" : "Switch to dark theme"));
    }
    sync();
    button.addEventListener("click", () => {
      root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
      try { localStorage.setItem("theme", root.dataset.theme); } catch (_) {}
      sync();
    });
  });
})();
