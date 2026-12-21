// @ts-check
/**
 * An element's Animation and Effects sections in the Properties panel.
 *
 * - **Animation**: one of the theme's animations, when it plays (scrolled
 *   into view, on load, in a loop), its duration and delay. Stored in the
 *   element's values (``motion``, ``motion_trigger``, ``motion_duration``,
 *   ``motion_delay``); the server checks them again when it renders.
 * - **Effects**: the theme's effects switched on for the element, stored in
 *   its style (``style.effects``), next to what the style editor edits.
 *
 * @module
 */

import { isMotionDuration, toggleEffect } from "../core/motion.js";
import { updateCanvasNode } from "./canvas.js";
import { motionOptions } from "./context.js";
import { state } from "./state.js";

/** The values of the Animation section (``mcms.components.global_fields``). */
export const MOTION_FIELDS = [
  "motion",
  "motion_trigger",
  "motion_duration",
  "motion_delay",
];

/**
 * Draw the Animation section.
 *
 * @param {HTMLElement} panel
 * @param {any} node
 */
export function renderMotionEditor(panel, node) {
  const section = document.createElement("details");
  section.className = "property-section mcms-motion-editor";
  section.open = Boolean(node.values.motion);

  const summary = document.createElement("summary");
  summary.textContent = "Animation";
  section.appendChild(summary);

  const animations = motionOptions.animations;
  if (!animations.length) {
    const note = document.createElement("p");
    note.className = "mcms-motion-note";
    note.textContent =
      "The site's theme has no animations. Add them in the theme editor.";
    section.appendChild(note);
  }

  const animation = select(
    [["", "None"], ...animations.map((name) => [name, name])],
    node.values.motion ?? "",
  );
  // An animation the theme no longer has stays shown, so it can be removed.
  if (node.values.motion && !animations.includes(node.values.motion)) {
    const missing = document.createElement("option");
    missing.value = node.values.motion;
    missing.textContent = `${node.values.motion} (not in the theme)`;
    missing.selected = true;
    animation.appendChild(missing);
  }
  const trigger = select(
    motionOptions.triggers,
    node.values.motion_trigger || "in-view",
  );
  const duration = textInput(node.values.motion_duration, "600ms");
  const delay = textInput(node.values.motion_delay, "0ms");

  const play = document.createElement("button");
  play.type = "button";
  play.textContent = "Play";
  play.title = "Play the animation on the canvas";
  play.addEventListener("click", () => replayOnCanvas(node.id));

  section.append(
    row("Animation", "motion", animation),
    row("Plays", "motion_trigger", trigger),
    row("Duration", "motion_duration", duration),
    row("Delay", "motion_delay", delay),
    play,
  );

  /** Show only what applies, and the Play button only with an animation. */
  function refresh() {
    const on = Boolean(animation.value);
    for (const input of [trigger, duration, delay]) {
      input.disabled = !on;
    }
    play.disabled = !on;
  }
  refresh();

  animation.addEventListener("change", () => {
    node.values.motion = animation.value;
    refresh();
    updateCanvasNode(node, "motion", true);
  });
  trigger.addEventListener("change", () => {
    node.values.motion_trigger = trigger.value;
    updateCanvasNode(node, "motion_trigger", true);
  });
  for (const [input, name] of /** @type {const} */ ([
    [duration, "motion_duration"],
    [delay, "motion_delay"],
  ])) {
    input.addEventListener("input", () => {
      const value = input.value.trim();
      const valid = isMotionDuration(value);
      input.classList.toggle("mcms-invalid", !valid);
      input.setAttribute("aria-invalid", String(!valid));
      if (valid) {
        node.values[name] = value;
        updateCanvasNode(node, name);
      }
    });
  }

  panel.appendChild(section);
}

/**
 * Draw the Effects section: one check box per effect of the theme.
 *
 * @param {HTMLElement} panel
 * @param {any} node
 * @param {{rest: Record<string, any>, emit: (immediate: boolean) => void}} styleEditor
 *   The element's style editor: effects are part of the style it sends.
 */
export function renderEffectsEditor(panel, node, styleEditor) {
  const effects = motionOptions.effects;
  const section = document.createElement("details");
  section.className = "property-section mcms-effects-editor";
  /** @type {string[]} */
  const current = Array.isArray(node.style?.effects) ? node.style.effects : [];
  section.open = current.length > 0;

  const summary = document.createElement("summary");
  summary.textContent = "Effects";
  section.appendChild(summary);

  if (!effects.length && !current.length) {
    const note = document.createElement("p");
    note.className = "mcms-motion-note";
    note.textContent =
      "The site's theme has no effects. Add them in the theme editor.";
    section.appendChild(note);
  }

  const names = [
    ...effects,
    ...current.filter((name) => !effects.includes(name)),
  ];
  for (const name of names) {
    const label = document.createElement("label");
    label.className = "mcms-effect-option";
    const box = document.createElement("input");
    box.type = "checkbox";
    box.value = name;
    box.checked = current.includes(name);
    box.addEventListener("change", () => {
      const now = Array.isArray(styleEditor.rest.effects)
        ? styleEditor.rest.effects
        : [];
      const next = toggleEffect(now, name, box.checked, effects);
      if (next.length) {
        styleEditor.rest.effects = next;
      } else {
        delete styleEditor.rest.effects;
      }
      // The style editor sends the whole style, effects included.
      styleEditor.emit(true);
    });
    const text = effects.includes(name) ? name : `${name} (not in the theme)`;
    label.append(box, document.createTextNode(` ${text}`));
    section.appendChild(label);
  }

  panel.appendChild(section);
}

/**
 * Play an element's animation again on the canvas.
 *
 * @param {string} nodeId
 */
export function replayOnCanvas(nodeId) {
  const element = /** @type {HTMLElement | null} */ (
    state.canvasDocument?.getElementById(nodeId) ?? null
  );
  if (!element || !element.classList.contains("mcms-motion")) {
    return;
  }
  element.classList.remove("mcms-motion");
  // Reading the layout makes the browser drop the animation before it is
  // added back, so it starts again from the beginning.
  void element.offsetWidth;
  element.classList.add("mcms-motion");
}

/**
 * A labelled row.
 *
 * @param {string} text
 * @param {string} name
 * @param {HTMLElement} input
 * @returns {HTMLElement}
 */
function row(text, name, input) {
  const field = document.createElement("div");
  field.className = "property-field";
  const label = document.createElement("label");
  label.textContent = text;
  input.id = `mcms-field-${name}`;
  input.dataset.field = name;
  label.htmlFor = input.id;
  field.append(label, input);
  return field;
}

/**
 * A select of ``[value, label]`` options.
 *
 * @param {string[][]} options
 * @param {string} value
 * @returns {HTMLSelectElement}
 */
function select(options, value) {
  const element = document.createElement("select");
  for (const [optionValue, label] of options) {
    const option = document.createElement("option");
    option.value = optionValue;
    option.textContent = label;
    option.selected = optionValue === value;
    element.appendChild(option);
  }
  return element;
}

/**
 * A text input for a duration.
 *
 * @param {string | undefined} value
 * @param {string} placeholder
 * @returns {HTMLInputElement}
 */
function textInput(value, placeholder) {
  const input = document.createElement("input");
  input.type = "text";
  input.value = value ?? "";
  input.placeholder = placeholder;
  input.spellcheck = false;
  input.autocomplete = "off";
  return input;
}
