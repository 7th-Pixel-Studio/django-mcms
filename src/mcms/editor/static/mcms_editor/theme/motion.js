// @ts-check
/**
 * The theme editor's Animations and Effects.
 *
 * - An **animation** is a set of keyframes (``from``, ``50%``, ``to``), each a
 *   set of CSS properties. Elements choose one in their Animation section.
 * - An **effect** is a named style (properties, states such as ``hover``,
 *   responsive rules). Elements and theme styles switch effects on by name.
 *
 * Every change goes to the server as an operation (``animation``,
 * ``effect``…), which checks the whole theme and answers with the new
 * working copy (C75); nothing here changes the working copy itself. The
 * sample page shows each animation and effect on a card.
 *
 * @module
 */

import { byKeyframe, isKeyframe, isMotionName } from "../core/motion.js";
import { StyleEditor } from "../widgets/style_editor.js";
import { currentTheme, styleStates } from "./context.js";
import { markThemeDirty } from "./dirty.js";
import {
  createThemeModalField,
  openThemeModal,
  showThemeModalFieldError,
} from "./modal.js";
import {
  compileThemePreview,
  schedulePreviewCompilation,
  showPreviewPage,
} from "./preview.js";
import { state } from "./state.js";
import { renderThemeTree, selectThemeItem } from "./tree.js";

/** What a CSS property name looks like (the server checks the same). */
const PROPERTY_NAME = /^-{0,2}[a-z][a-z0-9-]*$/;

/**
 * Starting points offered when an animation is added.
 *
 * @type {Record<string, Record<string, Record<string, string>>>}
 */
export const ANIMATION_STARTERS = {
  "Fade in": { from: { opacity: "0" }, to: { opacity: "1" } },
  "Rise in": {
    from: { opacity: "0", transform: "translateY(1.5rem)" },
    to: { opacity: "1", transform: "none" },
  },
  "Zoom in": {
    from: { opacity: "0", transform: "scale(0.92)" },
    to: { opacity: "1", transform: "none" },
  },
  "Slide in from the left": {
    from: { opacity: "0", transform: "translateX(-2rem)" },
    to: { opacity: "1", transform: "none" },
  },
};

/* --------------------------------------------------------------------------
 * Animations
 * -------------------------------------------------------------------------- */

/**
 * Draw an animation's keyframes in the Properties panel.
 *
 * @param {HTMLElement} panel
 * @param {string} identifier
 * @param {() => void} redraw Draw the panel again (after the server answers).
 */
export function renderAnimationProperties(panel, identifier, redraw) {
  const stored = currentTheme().animations?.[identifier];
  if (!stored) {
    panel.appendChild(paragraph("Animation not found."));
    return;
  }
  /** @type {Record<string, Record<string, string>>} */
  const frames = structuredClone(stored);

  panel.appendChild(
    paragraph(
      "Keyframes run from 'from' (the start) to 'to' (the end). Elements " +
        "choose this animation in their Animation section.",
    ),
  );
  panel.appendChild(
    actionButton("Play on the sample page", () => playAnimation(identifier)),
  );

  /** Send the keyframes (after the usual wait). */
  const send = () => {
    markThemeDirty();
    schedulePreviewCompilation(`animation-${identifier}`, {
      section: "animation",
      identifier,
      animation: frames,
    });
  };
  /** Send now and draw the panel again with the answer. */
  const sendNow = async () => {
    markThemeDirty();
    const result = await compileThemePreview({
      section: "animation",
      identifier,
      animation: frames,
    });
    if (result) {
      redraw();
    }
  };

  for (const frame of Object.keys(frames).sort(byKeyframe)) {
    const group = document.createElement("fieldset");
    group.className = "property-field-set mcms-keyframe";
    const legend = document.createElement("legend");
    legend.textContent = frame;
    group.appendChild(legend);

    for (const [property, value] of Object.entries(frames[frame])) {
      group.appendChild(
        propertyRow(property, String(value), {
          onValue(newValue) {
            frames[frame][property] = newValue;
            send();
          },
          onRemove() {
            delete frames[frame][property];
            void sendNow();
          },
        }),
      );
    }

    const actions = document.createElement("div");
    actions.className = "mcms-keyframe-actions";
    actions.append(
      actionButton("Add property", () =>
        openAddPropertyModal(frame, (name, value) => {
          frames[frame][name] = value;
          void sendNow();
        }),
      ),
    );
    if (Object.keys(frames).length > 1) {
      actions.append(
        actionButton(`Remove ${frame}`, () => {
          delete frames[frame];
          void sendNow();
        }),
      );
    }
    group.appendChild(actions);
    panel.appendChild(group);
  }

  panel.append(
    actionButton("Add keyframe", () =>
      openAddKeyframeModal(frames, (frame) => {
        frames[frame] = { opacity: "1" };
        void sendNow();
      }),
    ),
    deleteButton("animation", identifier),
  );
}

/**
 * Replay an animation's cards on the canvas and scroll the first into view.
 *
 * @param {string} name
 */
export function playAnimation(name) {
  const documentElement = state.canvasDocument;
  if (!documentElement) {
    return;
  }
  const cards = /** @type {HTMLElement[]} */ (
    Array.from(documentElement.querySelectorAll(".mcms-motion")).filter(
      (element) =>
        /** @type {HTMLElement} */ (element).style
          .getPropertyValue("--mcms-motion-name")
          .trim() === name,
    )
  );
  cards[0]?.scrollIntoView({ block: "center" });
  for (const card of cards) {
    card.classList.remove("mcms-motion");
    void card.offsetWidth;
    card.classList.add("mcms-motion");
  }
}

/* --------------------------------------------------------------------------
 * Effects
 * -------------------------------------------------------------------------- */

/**
 * Draw an effect in the Properties panel, with the style editor.
 *
 * @param {HTMLElement} panel
 * @param {string} identifier
 */
export function renderEffectProperties(panel, identifier) {
  const stored = currentTheme().effects?.[identifier];
  if (stored === undefined) {
    panel.appendChild(paragraph("Effect not found."));
    return;
  }

  panel.appendChild(
    paragraph(
      "An effect is a reusable set of properties. Its states (hover, " +
        "focus…) make it react. Elements switch it on in their Effects " +
        "section; theme styles list it in their effects.",
    ),
  );
  panel.appendChild(
    actionButton("Show on the sample page", () => showEffect(identifier)),
  );

  const box = document.createElement("div");
  new StyleEditor(box, {
    value: structuredClone(stored),
    states: styleStates,
    breakpoints: Object.entries(currentTheme().breakpoints ?? {}).map(
      ([name, query]) => ({ identifier: name, query: String(query) }),
    ),
    onChange: (style) => {
      markThemeDirty();
      schedulePreviewCompilation(`effect-${identifier}`, {
        section: "effect",
        identifier,
        effect: style ?? {},
      });
    },
  });
  panel.append(box, deleteButton("effect", identifier));
}

/**
 * Scroll the effect's card on the sample page into view.
 *
 * @param {string} name
 */
export function showEffect(name) {
  const card = state.canvasDocument?.querySelector(
    `.effect-${CSS.escape(name)}`,
  );
  card?.scrollIntoView({ block: "center" });
}

/**
 * Draw check boxes for the effects a theme style uses.
 *
 * @param {HTMLElement} panel
 * @param {Record<string, any>} style The panel's copy of the style.
 * @param {(style: Record<string, any>) => void} onChange
 */
export function renderStyleEffects(panel, style, onChange) {
  const effects = Object.keys(currentTheme().effects ?? {}).sort();
  /** @type {string[]} */
  const current = Array.isArray(style.effects) ? style.effects : [];
  if (!effects.length && !current.length) {
    return;
  }
  const group = document.createElement("fieldset");
  group.className = "property-field-set mcms-style-effects";
  const legend = document.createElement("legend");
  legend.textContent = "Effects";
  group.appendChild(legend);
  for (const name of [...new Set([...effects, ...current])]) {
    const label = document.createElement("label");
    label.className = "mcms-effect-option";
    const box = document.createElement("input");
    box.type = "checkbox";
    box.checked = current.includes(name);
    box.addEventListener("change", () => {
      const chosen = new Set(Array.isArray(style.effects) ? style.effects : []);
      if (box.checked) {
        chosen.add(name);
      } else {
        chosen.delete(name);
      }
      const next = [...chosen];
      if (next.length) {
        style.effects = next;
      } else {
        delete style.effects;
      }
      onChange(style);
    });
    label.append(box, document.createTextNode(` ${name}`));
    group.appendChild(label);
  }
  panel.appendChild(group);
}

/* --------------------------------------------------------------------------
 * Adding and deleting
 * -------------------------------------------------------------------------- */

/**
 * Send an addition or deletion, then show the theme tree from the answer.
 *
 * @param {Record<string, any>} operation
 * @param {string | null} select The tree branch to select, with ``identifier``.
 * @returns {Promise<boolean>}
 */
async function changeThenShow(operation, select) {
  markThemeDirty();
  const result = await compileThemePreview(operation);
  if (!result) {
    return false;
  }
  renderThemeTree();
  selectThemeItem(select ?? "theme", select ? operation.identifier : null);
  // The sample page shows every animation and effect: draw it again.
  const page = /** @type {HTMLSelectElement | null} */ (
    document.getElementById("theme-preview-page")
  );
  if (!page || page.value === "sample") {
    await showPreviewPage("sample");
  }
  return true;
}

/** Open the dialog that adds an animation. */
export function openCreateAnimationModal() {
  const form = document.createElement("form");
  form.addEventListener("submit", (event) => event.preventDefault());

  const nameInput = document.createElement("input");
  nameInput.type = "text";
  nameInput.placeholder = "rise-in";
  nameInput.autocomplete = "off";
  const nameField = createThemeModalField("Name", nameInput);

  const starter = document.createElement("select");
  for (const label of Object.keys(ANIMATION_STARTERS)) {
    starter.appendChild(new Option(label, label));
  }
  const starterField = createThemeModalField("Start from", starter);
  form.append(nameField, starterField);

  openThemeModal({
    title: "Add Animation",
    content: form,
    confirmLabel: "Add",
    onConfirm: () => {
      const name = nameInput.value.trim();
      if (!isMotionName(name)) {
        showThemeModalFieldError(
          nameField,
          "Use lowercase letters, digits and '-' (e.g. rise-in).",
        );
        nameInput.focus();
        return false;
      }
      if (currentTheme().animations?.[name]) {
        showThemeModalFieldError(nameField, "This animation already exists.");
        nameInput.focus();
        return false;
      }
      void changeThenShow(
        {
          section: "animation_add",
          identifier: name,
          animation: structuredClone(ANIMATION_STARTERS[starter.value]),
        },
        "animations",
      );
      return true;
    },
  });
  nameInput.focus();
}

/** Open the dialog that adds an effect. */
export function openCreateEffectModal() {
  const form = document.createElement("form");
  form.addEventListener("submit", (event) => event.preventDefault());

  const nameInput = document.createElement("input");
  nameInput.type = "text";
  nameInput.placeholder = "lift";
  nameInput.autocomplete = "off";
  const nameField = createThemeModalField("Name", nameInput);
  form.append(nameField);

  openThemeModal({
    title: "Add Effect",
    content: form,
    confirmLabel: "Add",
    onConfirm: () => {
      const name = nameInput.value.trim();
      if (!isMotionName(name)) {
        showThemeModalFieldError(
          nameField,
          "Use lowercase letters, digits and '-' (e.g. lift).",
        );
        nameInput.focus();
        return false;
      }
      if (currentTheme().effects?.[name]) {
        showThemeModalFieldError(nameField, "This effect already exists.");
        nameInput.focus();
        return false;
      }
      void changeThenShow(
        { section: "effect_add", identifier: name, effect: {} },
        "effects",
      );
      return true;
    },
  });
  nameInput.focus();
}

/**
 * A button that deletes an animation or effect (after asking).
 *
 * The server refuses to delete one a theme style still uses, and says which.
 *
 * @param {"animation" | "effect"} kind
 * @param {string} identifier
 * @returns {HTMLButtonElement}
 */
function deleteButton(kind, identifier) {
  const button = actionButton(`Delete ${kind}`, () => {
    if (
      !window.confirm(
        `Delete the ${kind} '${identifier}'? Elements that use it will ` +
          `no longer show it.`,
      )
    ) {
      return;
    }
    void changeThenShow({ section: `${kind}_delete`, identifier }, null);
  });
  button.classList.add("mcms-delete-item");
  return button;
}

/**
 * Open the dialog that adds a property to a keyframe.
 *
 * @param {string} frame
 * @param {(name: string, value: string) => void} onAdd
 */
function openAddPropertyModal(frame, onAdd) {
  const form = document.createElement("form");
  form.addEventListener("submit", (event) => event.preventDefault());
  const nameInput = document.createElement("input");
  nameInput.type = "text";
  nameInput.placeholder = "transform";
  nameInput.autocomplete = "off";
  const valueInput = document.createElement("input");
  valueInput.type = "text";
  valueInput.placeholder = "translateY(1rem)";
  valueInput.setAttribute("list", "theme-tokens");
  const nameField = createThemeModalField("Property", nameInput);
  const valueField = createThemeModalField("Value", valueInput);
  form.append(nameField, valueField);

  openThemeModal({
    title: `Add Property to ${frame}`,
    content: form,
    confirmLabel: "Add",
    onConfirm: () => {
      const name = nameInput.value.trim();
      const value = valueInput.value.trim();
      if (!PROPERTY_NAME.test(name)) {
        showThemeModalFieldError(nameField, "Use a CSS property name.");
        nameInput.focus();
        return false;
      }
      if (!value) {
        showThemeModalFieldError(valueField, "A value is required.");
        valueInput.focus();
        return false;
      }
      onAdd(name, value);
      return true;
    },
  });
  nameInput.focus();
}

/**
 * Open the dialog that adds a keyframe.
 *
 * @param {Record<string, any>} frames
 * @param {(frame: string) => void} onAdd
 */
function openAddKeyframeModal(frames, onAdd) {
  const form = document.createElement("form");
  form.addEventListener("submit", (event) => event.preventDefault());
  const input = document.createElement("input");
  input.type = "text";
  input.placeholder = "50%";
  input.autocomplete = "off";
  const field = createThemeModalField("Keyframe", input);
  form.append(field);

  openThemeModal({
    title: "Add Keyframe",
    content: form,
    confirmLabel: "Add",
    onConfirm: () => {
      const frame = input.value.trim();
      if (!isKeyframe(frame)) {
        showThemeModalFieldError(
          field,
          "Use from, to, or a percentage such as 50%.",
        );
        input.focus();
        return false;
      }
      if (frames[frame]) {
        showThemeModalFieldError(field, "This keyframe already exists.");
        input.focus();
        return false;
      }
      onAdd(frame);
      return true;
    },
  });
  input.focus();
}

/* --------------------------------------------------------------------------
 * Small parts
 * -------------------------------------------------------------------------- */

/**
 * A row editing one keyframe property's value, with a remove button.
 *
 * @param {string} property
 * @param {string} value
 * @param {{onValue: (value: string) => void, onRemove: () => void}} handlers
 * @returns {HTMLElement}
 */
function propertyRow(property, value, handlers) {
  const field = document.createElement("div");
  field.className = "property-field mcms-keyframe-property";
  const label = document.createElement("label");
  label.textContent = property;
  const input = document.createElement("input");
  input.type = "text";
  input.value = value;
  input.setAttribute("list", "theme-tokens");
  input.addEventListener("input", () => {
    const text = input.value.trim();
    const invalid = !text || /[;{}<>\\]/.test(text);
    input.classList.toggle("is-invalid", invalid);
    if (!invalid) {
      handlers.onValue(text);
    }
  });
  const remove = document.createElement("button");
  remove.type = "button";
  remove.textContent = "×";
  remove.title = `Remove ${property}`;
  remove.setAttribute("aria-label", `Remove ${property}`);
  remove.addEventListener("click", handlers.onRemove);
  label.htmlFor =
    input.id = `mcms-keyframe-${Math.random().toString(36).slice(2)}`;
  field.append(label, input, remove);
  return field;
}

/**
 * A plain button.
 *
 * @param {string} text
 * @param {() => void} onClick
 * @returns {HTMLButtonElement}
 */
function actionButton(text, onClick) {
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = text;
  button.addEventListener("click", onClick);
  return button;
}

/**
 * A paragraph of help.
 *
 * @param {string} text
 * @returns {HTMLParagraphElement}
 */
function paragraph(text) {
  const element = document.createElement("p");
  element.className = "mcms-theme-help";
  element.textContent = text;
  return element;
}
