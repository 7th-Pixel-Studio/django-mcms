// @ts-check
/**
 * The file detail page: clicking an image sets its focal point (the fields
 * "focal_x" and "focal_y", in percent), and the marker follows the fields.
 */
document.addEventListener("DOMContentLoaded", () => {
  const box = document.querySelector("[data-mcms-focal][data-editable]");
  const x = /** @type {HTMLInputElement | null} */ (
    document.querySelector('input[name="focal_x"]')
  );
  const y = /** @type {HTMLInputElement | null} */ (
    document.querySelector('input[name="focal_y"]')
  );
  if (!box || !x || !y) {
    return;
  }
  const image = /** @type {HTMLImageElement} */ (box.querySelector("img"));
  const marker = /** @type {HTMLElement} */ (
    box.querySelector(".mcms-focal__marker")
  );

  /** @param {string} value */
  const percent = (value) => Math.min(100, Math.max(0, Number(value) || 0));

  const showMarker = () => {
    marker.style.left = `${percent(x.value)}%`;
    marker.style.top = `${percent(y.value)}%`;
  };

  image.addEventListener("click", (event) => {
    const rect = image.getBoundingClientRect();
    x.value = String(
      Math.round(((event.clientX - rect.left) / rect.width) * 100),
    );
    y.value = String(
      Math.round(((event.clientY - rect.top) / rect.height) * 100),
    );
    showMarker();
  });
  x.addEventListener("input", showMarker);
  y.addEventListener("input", showMarker);
});
