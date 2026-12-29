// Menu, gallery viewer and click-to-load embeds. The site stays usable without this file.
document.documentElement.classList.add("js");

// --- Menu ---------------------------------------------------------------
const menu = document.querySelector(".site-menu");
const menuButton = document.querySelector("[data-menu-button]");
const dropdownButtons = [...document.querySelectorAll(".has-submenu > button")];

function setExpanded(button, panel, open) {
  button.setAttribute("aria-expanded", String(open));
  panel.classList.toggle("is-open", open);
}

function closeDropdowns(except) {
  dropdownButtons.forEach((button) => {
    if (button !== except) setExpanded(button, button.nextElementSibling, false);
  });
}

menuButton?.addEventListener("click", () => {
  setExpanded(menuButton, menu, menuButton.getAttribute("aria-expanded") !== "true");
});

dropdownButtons.forEach((button) => {
  button.addEventListener("click", () => {
    closeDropdowns(button);
    setExpanded(button, button.nextElementSibling, button.getAttribute("aria-expanded") !== "true");
  });
});

document.addEventListener("click", (event) => {
  if (!event.target.closest(".has-submenu")) closeDropdowns();
});

document.addEventListener("keydown", (event) => {
  if (event.key !== "Escape") return;
  const openDropdown = dropdownButtons.find((b) => b.getAttribute("aria-expanded") === "true");
  if (openDropdown) {
    closeDropdowns();
    openDropdown.focus();
  } else if (menuButton?.getAttribute("aria-expanded") === "true") {
    setExpanded(menuButton, menu, false);
    menuButton.focus();
  }
});

// --- Videos and maps load only when asked, so no third party is contacted before then ---
document.addEventListener("click", (event) => {
  const button = event.target.closest("[data-embed]");
  if (!button) return;
  const frame = document.createElement("iframe");
  frame.src = button.dataset.embed;
  frame.title = button.dataset.embedTitle;
  frame.allow = "autoplay; fullscreen; picture-in-picture";
  frame.allowFullscreen = true;
  frame.referrerPolicy = "strict-origin-when-cross-origin";
  frame.className = "absolute inset-0 size-full border-0";
  button.replaceWith(frame);
  frame.focus();
});

// --- Gallery viewer -----------------------------------------------------
const viewer = document.querySelector("[data-viewer]");
if (viewer) {
  const image = viewer.querySelector("img");
  const caption = viewer.querySelector("[data-viewer-caption]");
  const items = [...document.querySelectorAll("[data-full]")];
  let current = 0;

  const show = (index) => {
    current = (index + items.length) % items.length;
    image.src = items[current].dataset.full;
    image.alt = items[current].dataset.alt;
    caption.textContent = items[current].dataset.caption;
  };

  items.forEach((item, index) => {
    item.addEventListener("click", (event) => {
      event.preventDefault();
      show(index);
      viewer.showModal();
    });
  });
  viewer.addEventListener("click", (event) => {
    if (event.target === viewer || event.target.closest("[data-viewer-close]")) viewer.close();
    if (event.target.closest("[data-viewer-next]")) show(current + 1);
    if (event.target.closest("[data-viewer-previous]")) show(current - 1);
  });
  viewer.addEventListener("keydown", (event) => {
    if (event.key === "ArrowRight") show(current + 1);
    if (event.key === "ArrowLeft") show(current - 1);
  });
}

// --- Forms: move to the summary after an error, and prevent double sending ---
document.querySelector("[data-focus]")?.focus();
document.querySelectorAll("form[data-request-form]").forEach((form) => {
  form.addEventListener("submit", () => {
    const button = form.querySelector("[type=submit]");
    setTimeout(() => (button.disabled = true));
  });
});
window.addEventListener("pageshow", (event) => {
  if (event.persisted) {
    document.querySelectorAll("form [type=submit]").forEach((button) => (button.disabled = false));
  }
});
