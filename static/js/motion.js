// Reveals content as it scrolls into view. The movement itself is CSS (see "Motion" in app.css).
//
// data-reveal           fades up; "left", "right" and "image" are the other styles
// data-reveal-each      the same for every child, one shortly after another
//
// Nothing is hidden without this script, so a blocked or failed file never hides content.
const targets = document.querySelectorAll("[data-reveal], [data-reveal-each] > *");
const calm = window.matchMedia("(prefers-reduced-motion: reduce)");

if (targets.length && !calm.matches) {
  const LONGEST_QUEUE = 5;
  const waiting = new Set();

  const finish = (element) => {
    element.classList.remove("reveal-wait", "reveal-in");
    element.style.removeProperty("--order");
    if (!element.getAttribute("style")) element.removeAttribute("style");
  };

  const observer = new IntersectionObserver((entries) => {
    entries.filter((entry) => entry.isIntersecting).forEach(({ target }, order) => {
      observer.unobserve(target);
      waiting.delete(target);
      target.style.setProperty("--order", Math.min(order, LONGEST_QUEUE));
      target.classList.replace("reveal-wait", "reveal-in");
      // Clean up afterwards, so hover effects and layout are exactly as without the script.
      Promise.allSettled(target.getAnimations({ subtree: true }).map((item) => item.finished))
        .then(() => finish(target));
    });
  }, { rootMargin: "0px 0px -8% 0px" });

  // If the page has been painted already, hiding something on screen would make it flicker.
  const painted = performance.getEntriesByType("paint").length > 0;
  // Measure everything first and change classes afterwards, to avoid repeated layout work.
  const chosen = [...targets].filter(
    (element) => !painted || element.getBoundingClientRect().top > window.innerHeight,
  );
  chosen.forEach((element) => {
    element.classList.add("reveal-wait");
    waiting.add(element);
    observer.observe(element);
  });

  const showAll = () => {
    observer.disconnect();
    waiting.forEach(finish);
    waiting.clear();
  };
  window.addEventListener("beforeprint", showAll);
  calm.addEventListener("change", showAll);
}
