/**
 * MCMS Motion Plugin
 *
 * Plays the animations of elements set to "When scrolled into view" as each
 * one comes into view. The renderer marks those elements:
 *
 *   <div class="card mcms-motion" data-mcms-motion="in-view" style="--mcms-motion-name: fade-up">
 *
 * The theme's CSS plays every animation at once by default, so without this
 * script (or without JavaScript) nothing stays hidden. This script:
 *
 * 1. marks the elements already in view as played (``mcms-in-view``), so
 *    their animation keeps running;
 * 2. adds ``mcms-motion-ready`` to ``<html>``: the other elements wait,
 *    invisible but still read by screen readers;
 * 3. adds ``mcms-in-view`` to each of them when it comes into view, which
 *    starts its animation from the beginning. Each plays once.
 *
 * Visitors who ask for reduced motion, and browsers without
 * IntersectionObserver, keep the default: everything shows at once.
 */
(() => {
  "use strict";

  const PLAYED = "mcms-in-view";
  const READY = "mcms-motion-ready";
  const SELECTOR = '.mcms-motion[data-mcms-motion="in-view"]';

  if (
    !("IntersectionObserver" in window) ||
    window.matchMedia("(prefers-reduced-motion: reduce)").matches
  ) {
    return;
  }

  /**
   * Whether ``element`` is at least partly inside the viewport.
   *
   * @param {Element} element
   * @returns {boolean}
   */
  function isInView(element) {
    const box = element.getBoundingClientRect();
    return (
      box.bottom > 0 &&
      box.top < window.innerHeight &&
      box.right > 0 &&
      box.left < window.innerWidth
    );
  }

  const observer = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (entry.isIntersecting) {
          entry.target.classList.add(PLAYED);
          observer.unobserve(entry.target);
        }
      }
    },
    // Start a little after the element's top edge comes into view.
    { rootMargin: "0px 0px -8% 0px", threshold: 0 },
  );

  /** Watch the elements of the page (once each). */
  function watch() {
    for (const element of document.querySelectorAll(SELECTOR)) {
      if (element.classList.contains(PLAYED)) {
        continue;
      }
      if (isInView(element)) {
        element.classList.add(PLAYED);
      } else {
        observer.observe(element);
      }
    }
    document.documentElement.classList.add(READY);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", watch, { once: true });
  } else {
    watch();
  }
})();
