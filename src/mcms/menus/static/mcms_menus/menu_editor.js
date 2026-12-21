// @ts-check
/**
 * The admin's editor of a menu's links (mcms_menus/menu_items_widget.html).
 *
 * The links live in the form's textarea as JSON (mcms.menus.items); this
 * script shows them as a nested list to change, and writes the JSON back on
 * every change. Without JavaScript the JSON itself is edited.
 *
 * A link leads to a page of the site or to an address, and can hold links,
 * down to the third level.
 */
(() => {
  "use strict";

  /**
   * @typedef {{label: string, page: string | null, url: string, new_tab: boolean, children: Item[]}} Item
   * @typedef {{id: string, title: string, path: string}} PageChoice
   */

  /**
   * @template {keyof HTMLElementTagNameMap} K
   * @param {K} tag
   * @param {Record<string, string>} [props]
   * @param {(Node | string)[]} [children]
   * @returns {HTMLElementTagNameMap[K]}
   */
  function el(tag, props = {}, children = []) {
    const element = document.createElement(tag);
    Object.entries(props).forEach(([key, value]) => {
      if (key === "text") {
        element.textContent = value;
      } else {
        element.setAttribute(key, value);
      }
    });
    element.append(...children);
    return element;
  }

  /**
   * @param {any} raw
   * @returns {Item[]}
   */
  function normalise(raw) {
    if (!Array.isArray(raw)) {
      return [];
    }
    return raw
      .filter((item) => item && typeof item === "object")
      .map((item) => ({
        label: String(item.label ?? ""),
        page: item.page ? String(item.page) : null,
        url: String(item.url ?? ""),
        new_tab: Boolean(item.new_tab),
        children: normalise(item.children),
      }));
  }

  /** @param {Item[]} items @returns {number} levels below and including these */
  function height(items) {
    return items.length
      ? 1 + Math.max(...items.map((item) => height(item.children)))
      : 0;
  }

  /** @param {HTMLElement} root */
  function setUp(root) {
    const textarea = /** @type {HTMLTextAreaElement} */ (
      root.querySelector("textarea")
    );
    const tree = /** @type {HTMLElement} */ (
      root.querySelector(".mcms-menu-editor__tree")
    );
    const maxDepth = Number(root.dataset.maxDepth || 3);
    /** @type {PageChoice[]} */
    const pages = JSON.parse(
      root.querySelector("#mcms-menu-pages")?.textContent || "[]",
    );

    /** @type {Item[]} */
    let items;
    try {
      items = normalise(JSON.parse(textarea.value || "[]"));
    } catch {
      // Leave invalid JSON (from a refused save) to be fixed by hand.
      return;
    }

    textarea.hidden = true;
    root.querySelector(".mcms-menu-editor__nojs")?.remove();
    const showJson = el("button", {
      type: "button",
      class: "button mcms-menu-editor__json",
      text: "Show JSON",
    });
    showJson.addEventListener("click", () => {
      textarea.hidden = !textarea.hidden;
      showJson.textContent = textarea.hidden ? "Show JSON" : "Hide JSON";
    });
    root.append(showJson);

    const write = () => {
      textarea.value = JSON.stringify(items, null, 2);
    };

    /**
     * The list holding the item at ``path`` (indexes from the top).
     *
     * @param {number[]} path
     * @returns {Item[]}
     */
    const listAt = (path) => {
      let list = items;
      path.slice(0, -1).forEach((index) => {
        list = list[index].children;
      });
      return list;
    };

    /** @param {number[] | null} focusPath */
    const render = (focusPath = null) => {
      tree.replaceChildren(list(items, [], 1));
      write();
      if (focusPath) {
        const where = `[data-path="${focusPath.join(".")}"]`;
        /** @type {HTMLElement | null} */ (
          tree.querySelector(`${where} input, ${where} select`)
        )?.focus();
      }
    };

    /**
     * @param {Item[]} entries
     * @param {number[]} parentPath
     * @param {number} depth
     */
    const list = (entries, parentPath, depth) => {
      const ul = el("ul", { class: "mcms-menu-editor__list" });
      entries.forEach((item, index) => {
        ul.append(row(item, [...parentPath, index], depth));
      });
      const add = el("button", {
        type: "button",
        class: "button",
        text: depth === 1 ? "+ Add link" : "+ Add link inside",
      });
      add.addEventListener("click", () => {
        entries.push({
          label: "",
          page: null,
          url: "",
          new_tab: false,
          children: [],
        });
        render([...parentPath, entries.length - 1]);
      });
      if (depth > 1 && !entries.length) {
        return ul; // the parent row has its own "Add link inside"
      }
      ul.append(el("li", { class: "mcms-menu-editor__add" }, [add]));
      return ul;
    };

    /**
     * @param {Item} item
     * @param {number[]} path
     * @param {number} depth
     */
    const row = (item, path, depth) => {
      const li = el("li", {
        class: "mcms-menu-editor__item",
        "data-path": path.join("."),
      });
      const fields = el("div", { class: "mcms-menu-editor__fields" });

      const kind = el("select", { "aria-label": "Leads to" }, [
        el("option", { value: "page", text: "Page" }),
        el("option", { value: "url", text: "Address" }),
      ]);
      kind.value = item.page || (!item.url && pages.length) ? "page" : "url";

      const page = el("select", { "aria-label": "Page" }, [
        el("option", { value: "", text: "Choose a page…" }),
        ...pages.map((choice) =>
          el("option", {
            value: choice.id,
            text: `${choice.title} (${choice.path})`,
          }),
        ),
      ]);
      page.value = item.page ?? "";

      const url = el("input", {
        type: "text",
        "aria-label": "Address",
        placeholder: "/shop/ or https://…",
        value: item.url,
      });

      const label = el("input", {
        type: "text",
        "aria-label": "Label",
        placeholder: "Label",
        value: item.label,
        maxlength: "100",
      });

      const showKind = () => {
        const isPage = kind.value === "page";
        page.hidden = !isPage;
        url.hidden = isPage;
        const chosen = pages.find((choice) => choice.id === page.value);
        label.placeholder =
          isPage && chosen ? `${chosen.title} (the page's title)` : "Label";
      };
      kind.addEventListener("change", () => {
        if (kind.value === "page") {
          item.page = page.value || null;
          item.url = "";
        } else {
          item.page = null;
          item.url = url.value;
        }
        showKind();
        write();
      });
      page.addEventListener("change", () => {
        item.page = page.value || null;
        showKind();
        write();
      });
      url.addEventListener("input", () => {
        item.url = url.value;
        write();
      });
      label.addEventListener("input", () => {
        item.label = label.value;
        write();
      });

      const newTab = el("input", { type: "checkbox" });
      newTab.checked = item.new_tab;
      newTab.addEventListener("change", () => {
        item.new_tab = newTab.checked;
        write();
      });

      showKind();
      fields.append(
        label,
        kind,
        page,
        url,
        el("label", { class: "mcms-menu-editor__tab" }, [newTab, " New tab"]),
      );

      const siblings = listAt(path);
      const index = path[path.length - 1];
      /**
       * @param {string} text
       * @param {string} title
       * @param {boolean} enabled
       * @param {() => number[]} action returns where the item is afterwards
       */
      const button = (text, title, enabled, action) => {
        const control = el("button", {
          type: "button",
          class: "button mcms-menu-editor__action",
          title,
          "aria-label": title,
          text,
        });
        control.disabled = !enabled;
        control.addEventListener("click", () => render(action()));
        return control;
      };
      const actions = el("div", { class: "mcms-menu-editor__actions" }, [
        button("↑", "Move up", index > 0, () => {
          siblings.splice(index - 1, 0, ...siblings.splice(index, 1));
          return [...path.slice(0, -1), index - 1];
        }),
        button("↓", "Move down", index < siblings.length - 1, () => {
          siblings.splice(index + 1, 0, ...siblings.splice(index, 1));
          return [...path.slice(0, -1), index + 1];
        }),
        button("←", "Move out one level", depth > 1, () => {
          const parentPath = path.slice(0, -1);
          const outer = listAt(parentPath);
          const parentIndex = parentPath[parentPath.length - 1];
          const [moved] = siblings.splice(index, 1);
          outer.splice(parentIndex + 1, 0, moved);
          return [...parentPath.slice(0, -1), parentIndex + 1];
        }),
        button(
          "→",
          "Move into the link above",
          index > 0 && depth + 1 + height(item.children) <= maxDepth,
          () => {
            const [moved] = siblings.splice(index, 1);
            const target = siblings[index - 1];
            target.children.push(moved);
            return [
              ...path.slice(0, -1),
              index - 1,
              target.children.length - 1,
            ];
          },
        ),
        button("✕", "Remove (with the links inside it)", true, () => {
          siblings.splice(index, 1);
          return path.slice(0, -1).length ? path.slice(0, -1) : [];
        }),
      ]);
      if (depth < maxDepth) {
        const inside = el("button", {
          type: "button",
          class: "button mcms-menu-editor__action",
          text: "+ Link inside",
        });
        inside.addEventListener("click", () => {
          item.children.push({
            label: "",
            page: null,
            url: "",
            new_tab: false,
            children: [],
          });
          render([...path, item.children.length - 1]);
        });
        actions.append(inside);
      }

      li.append(
        el("div", { class: "mcms-menu-editor__row" }, [fields, actions]),
      );
      if (item.children.length) {
        li.append(list(item.children, path, depth + 1));
      }
      return li;
    };

    render();
  }

  document.addEventListener("DOMContentLoaded", () => {
    document
      .querySelectorAll(".mcms-menu-editor")
      .forEach((root) => setUp(/** @type {HTMLElement} */ (root)));
  });
})();
