// Confirm destructive POST forms marked with data-confirm.
document.querySelectorAll("form[data-confirm]").forEach(function (form) {
  form.addEventListener("submit", function (event) {
    if (!window.confirm(form.getAttribute("data-confirm"))) {
      event.preventDefault();
    }
  });
});

// Highlight the nav link for the current page.
document.querySelectorAll(".nav-links a[href]").forEach(function (link) {
  var href = link.getAttribute("href");
  if (!href) return;

  var target = new URL(href, window.location.href);
  var current = new URL(window.location.href);
  var matchesCurrentPage = target.pathname === current.pathname &&
    Array.from(target.searchParams).every(function (entry) {
      return current.searchParams.get(entry[0]) === entry[1];
    });

  if (matchesCurrentPage) {
    link.classList.add("active");
    link.setAttribute("aria-current", "page");
  }
});

// Keep the footer year current.
var yearEl = document.getElementById("year-now");
if (yearEl) {
  yearEl.textContent = new Date().getFullYear();
}

var languageSelect = document.getElementById("language-select");
if (languageSelect) {
  languageSelect.addEventListener("change", function () {
    languageSelect.form.requestSubmit();
  });
}

// Persist the selected theme across all Soul pages.
var themeToggle = document.getElementById("theme-toggle");
if (themeToggle) {
  var refreshThemeToggle = function () {
    var dark = document.documentElement.getAttribute("data-theme") === "dark";
    var label = dark ? themeToggle.dataset.labelLight : themeToggle.dataset.labelDark;
    themeToggle.setAttribute("aria-label", label);
    themeToggle.setAttribute("title", label);
  };

  refreshThemeToggle();
  themeToggle.addEventListener("click", function () {
    var next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", next);
    localStorage.setItem("soul-theme", next);
    refreshThemeToggle();
  });
}
