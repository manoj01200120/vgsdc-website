// Plays, pauses and gently tilts the homepage rings. The movement itself is CSS.
const hero = document.querySelector("[data-hero]");
const toggle = hero?.querySelector("[data-hero-toggle]");

if (hero && toggle) {
  const stage = hero.querySelector(".hero-rings__stage");
  const calm = window.matchMedia("(prefers-reduced-motion: reduce)");
  const STORAGE_KEY = "hero-animation";
  let saved = null;
  try {
    saved = localStorage.getItem(STORAGE_KEY);
  } catch {
    // Storage can be blocked; the button still works for this visit.
  }

  // Reduced motion starts paused. A visitor's own choice always wins.
  let wanted = saved ? saved === "play" : !calm.matches;
  let onScreen = true;

  const update = () => {
    hero.classList.toggle("is-playing", wanted && onScreen && !document.hidden);
    toggle.querySelector("[data-when-playing]").hidden = !wanted;
    toggle.querySelector("[data-when-paused]").hidden = wanted;
  };

  toggle.addEventListener("click", () => {
    wanted = !wanted;
    try {
      localStorage.setItem(STORAGE_KEY, wanted ? "play" : "pause");
    } catch {
      // See above.
    }
    update();
  });

  // Save battery when nobody can see it.
  document.addEventListener("visibilitychange", update);
  new IntersectionObserver(([entry]) => {
    onScreen = entry.isIntersecting;
    update();
  }).observe(hero);

  if (hero.dataset.followPointer === "true" && window.matchMedia("(hover: hover)").matches) {
    let queued = false;
    hero.addEventListener("pointermove", (event) => {
      if (queued || !hero.classList.contains("is-playing")) return;
      queued = true;
      requestAnimationFrame(() => {
        const box = hero.getBoundingClientRect();
        const x = (event.clientX - box.left) / box.width - 0.5;
        const y = (event.clientY - box.top) / box.height - 0.5;
        stage.style.setProperty("--tilt-x", `${(-y * 9).toFixed(2)}deg`);
        stage.style.setProperty("--tilt-y", `${(x * 9).toFixed(2)}deg`);
        queued = false;
      });
    });
  }

  toggle.hidden = false;
  update();
}
