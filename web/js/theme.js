/* Tema terang/gelap. Dimuat di <head> SEBELUM CSS dirender (tanpa kedip).
   Default mengikuti perangkat; pilihan pengguna disimpan di localStorage. Event "themechange" untuk shader & 3D. */
(function () {
  const KEY = "roever.theme", root = document.documentElement;
  const saved = () => { try { return localStorage.getItem(KEY); } catch { return null; } };
  const sys = () => matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark";
  function apply(t) {
    root.dataset.theme = t;
    const m = document.querySelector('meta[name="theme-color"]'); if (m) m.content = t === "light" ? "#EEF5FB" : "#030810";
    document.querySelectorAll("[data-theme-toggle]").forEach(b => { b.setAttribute("aria-label", t === "light" ? "Ganti ke mode gelap" : "Ganti ke mode terang"); b.dataset.mode = t; });
    dispatchEvent(new CustomEvent("themechange", { detail: t }));
  }
  apply(saved() || sys());
  matchMedia("(prefers-color-scheme: light)").addEventListener("change", () => { if (!saved()) apply(sys()); });
  window.Theme = {
    get: () => root.dataset.theme,
    isLight: () => root.dataset.theme === "light",
    toggle() { const t = root.dataset.theme === "light" ? "dark" : "light"; try { localStorage.setItem(KEY, t); } catch {} apply(t); },
  };
  // tombol: <button data-theme-toggle></button> (ikon dari CSS)
  document.addEventListener("click", e => { if (e.target.closest("[data-theme-toggle]")) Theme.toggle(); });
  document.addEventListener("DOMContentLoaded", () => apply(root.dataset.theme));
})();
