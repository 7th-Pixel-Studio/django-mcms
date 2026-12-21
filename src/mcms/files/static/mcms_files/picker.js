class FilePicker {
  constructor(options = {}) {
    this.category = options.category ?? null;
    this.multiple = options.multiple ?? false;
    this.onSelect = options.onSelect ?? (() => {});

    this.page = 1;
    this.search = "";
    // "" every folder; "/" the top level; else a folder and its folders.
    this.folder = "";
    this.selected = null;
    this.files = null;

    this.root = document.getElementById("mcms-file-picker");

    if (!this.root) {
      throw new Error("MCMS File Picker root element was not found.");
    }

    // The picker's URLs come from mcms_files/picker.html, where Django
    // resolves them, so they follow wherever mcms.files.urls is included.
    this.url = options.url ?? this.root.dataset.url;
    this.uploadUrl = options.uploadUrl ?? this.root.dataset.uploadUrl;

    if (!this.url || !this.uploadUrl) {
      // picker.html and picker.js are from different versions (a cached copy).
      console.error(
        "MCMS File Picker: mcms_files/picker.html has no data-url. Reload the " +
          "page without the cache (Ctrl+Shift+R).",
      );
    }

    this.grid = this.root.querySelector(".mcms-file-picker__grid");

    this.searchInput = this.root.querySelector(".mcms-file-picker__search");

    // Missing from a picker.html older than this script: no folders then.
    this.folderSelect = this.root.querySelector(".mcms-file-picker__folder");

    this.categories = this.root.querySelector(".mcms-file-picker__categories");

    this.selectButton = this.root.querySelector("[data-file-picker-select]");

    this.pagination = this.root.querySelector(".mcms-file-picker__pagination");

    this.emptyState = this.root.querySelector(".mcms-file-picker__empty");

    this.loadingState = this.root.querySelector(".mcms-file-picker__loading");

    this.errorState = this.root.querySelector(".mcms-file-picker__error");

    this.uploadButton = this.root.querySelector("[data-file-picker-upload]");

    this.uploadInput = this.root.querySelector(
      "[data-file-picker-upload-input]",
    );

    this.bindEvents();
    this.renderCategories();
  }

  bindEvents() {
    this.searchInput.addEventListener("input", this.handleSearch.bind(this));

    this.folderSelect?.addEventListener("change", () => {
      this.folder = this.folderSelect.value;
      this.page = 1;
      this.loadFiles();
    });

    this.selectButton.addEventListener(
      "click",
      this.confirmSelection.bind(this),
    );

    this.root
      .querySelectorAll("[data-file-picker-close]")
      .forEach((element) => {
        element.addEventListener("click", () => this.close());
      });

    this.uploadButton.addEventListener("click", () => {
      const ACCEPT_BY_CATEGORY = {
        image: "image/*",
        video: "video/*",
        audio: "audio/*",
      };

      if (this.category) {
        this.uploadInput.accept = ACCEPT_BY_CATEGORY[this.category] ?? "";
      }
      this.uploadInput.click();
    });

    this.uploadInput.addEventListener("change", () => {
      const [file] = this.uploadInput.files;

      if (!file) {
        return;
      }

      this.upload(file);
    });
  }

  async upload(file) {
    if (!file) {
      return;
    }

    const formData = new FormData();
    formData.append("file", file);
    // Into the folder being looked at ("" and "/": the top level).
    formData.append("folder", this.folder);

    this.setLoading(true);

    try {
      const response = await fetch(this.uploadUrl, {
        method: "POST",
        body: formData,
        headers: {
          "X-CSRFToken": this.getCsrfToken(),
        },
      });

      const data = await this.readJson(response);

      if (!response.ok) {
        throw new Error(data.error ?? "The file could not be uploaded.");
      }

      this.showError(null);
      const uploadedFile = data.file;

      this.addUploadedFile(uploadedFile);
      this.select(uploadedFile);
    } catch (error) {
      console.error("MCMS File Picker upload failed:", error);
      this.showError(`Upload failed: ${error.message}`);
    } finally {
      this.setLoading(false);
      this.uploadInput.value = "";
    }
  }

  addUploadedFile(file) {
    this.files.unshift(file);

    this.renderFiles(this.files, file);
  }

  select(file) {
    this.selected = file;

    this.updateSelectButton();
  }

  renderCategories() {
    if (this.category) {
      this.categories.hidden = true;
      return;
    }

    const categories = [
      ["", "All"],
      ["image", "Images"],
      ["document", "Documents"],
      ["video", "Videos"],
      ["audio", "Audio"],
      ["other", "Other"],
    ];

    this.categories.replaceChildren();

    categories.forEach(([value, label]) => {
      const button = document.createElement("button");

      button.type = "button";
      button.className = "mcms-file-picker__category";

      button.textContent = label;
      button.dataset.category = value;

      if (!value) {
        button.classList.add("is-active");
      }

      button.addEventListener("click", () => {
        this.setCategory(value || null);
      });

      this.categories.append(button);
    });
  }

  async open() {
    this.root.hidden = false;

    this.page = 1;
    this.selected = null;

    this.updateSelectButton();

    await this.loadFiles();
  }

  close() {
    this.root.hidden = true;
  }

  setCategory(category) {
    this.category = category;
    this.page = 1;

    this.categories.querySelectorAll("button").forEach((button) => {
      button.classList.toggle(
        "is-active",
        button.dataset.category === (category ?? ""),
      );
    });

    this.loadFiles();
  }

  handleSearch() {
    clearTimeout(this.searchTimer);

    this.searchTimer = setTimeout(() => {
      this.search = this.searchInput.value.trim();
      this.page = 1;

      this.loadFiles();
    }, 300);
  }

  async loadFiles() {
    this.setLoading(true);

    const params = new URLSearchParams();

    if (this.search) {
      params.set("search", this.search);
    }

    if (this.category) {
      params.set("category", this.category);
    }

    if (this.folder) {
      params.set("folder", this.folder);
    }

    params.set("page", this.page);

    try {
      const response = await fetch(`${this.url}?${params}`);
      const data = await this.readJson(response);

      if (!response.ok) {
        throw new Error(
          data.error ?? `the server answered ${response.status}.`,
        );
      }

      this.showError(null);
      this.renderFiles(data.results);
      this.renderFolders(data.folders ?? []);
      this.renderPagination(data.pagination);
    } catch (error) {
      console.error("MCMS File Picker could not load files:", error);
      this.showError(`Files could not be loaded: ${error.message}`);
    } finally {
      this.setLoading(false);
    }
  }

  /**
   * Return the JSON body of a picker response.
   *
   * The picker's endpoints always answer JSON. An HTML page means the request
   * went to the wrong address (most often an outdated, cached copy of this
   * script, or the picker URLs missing from the URLconf) or the server failed.
   */
  async readJson(response) {
    const type = response.headers.get("Content-Type") ?? "";

    if (!type.includes("application/json")) {
      throw new Error(
        `the server answered ${response.status} with a web page instead of ` +
          `file data (${response.url}). Reload the page without the cache ` +
          "(Ctrl+Shift+R); if that does not help, check the server log.",
      );
    }
    return response.json();
  }

  /** Show a message in the picker, or hide it with ``null``. */
  showError(message) {
    if (!this.errorState) {
      return;
    }
    this.errorState.textContent = message ?? "";
    this.errorState.hidden = !message;
  }

  /** Fill the folder menu, keeping the folder chosen. */
  renderFolders(folders) {
    if (!this.folderSelect) {
      return;
    }
    const keep = [...this.folderSelect.options].slice(0, 2);
    const options = folders.map((folder) => {
      const option = document.createElement("option");
      const depth = folder.split("/").length - 1;
      option.value = folder;
      option.textContent = "\u2003".repeat(depth) + folder.split("/").pop();
      return option;
    });
    this.folderSelect.replaceChildren(...keep, ...options);
    if (this.folder && !folders.includes(this.folder) && this.folder !== "/") {
      // An empty folder disappears; show every file again.
      this.folder = "";
    }
    this.folderSelect.value = this.folder;
  }

  renderFiles(files, preSelected = null) {
    this.files = files;
    this.grid.replaceChildren();

    this.emptyState.hidden = files.length !== 0;

    files.forEach((file) => {
      this.grid.append(this.createFileElement(file, preSelected));
    });
  }

  createFileElement(file, preSelected = null) {
    const element = document.createElement("button");

    element.type = "button";
    element.className = "mcms-file-picker__item";

    element.dataset.fileId = file.id;

    const preview = document.createElement("div");

    preview.className = "mcms-file-picker__preview";

    if (file.category === "image") {
      const image = document.createElement("img");

      image.src = file.url;
      image.alt = file.alt_text || file.name;

      preview.append(image);
    } else {
      preview.textContent = file.category.toUpperCase();
    }

    const name = document.createElement("div");

    name.className = "mcms-file-picker__name";

    name.textContent = file.name;

    element.append(preview, name);

    element.addEventListener("click", () => {
      this.selectFile(file, element);
    });

    if (preSelected && file == preSelected) {
      this.selectFile(file, element);
    }

    return element;
  }

  selectFile(file, element) {
    this.selected = file;

    this.grid.querySelectorAll(".is-selected").forEach((item) => {
      item.classList.remove("is-selected");
    });

    element.classList.add("is-selected");

    this.updateSelectButton();
  }

  updateSelectButton() {
    this.selectButton.disabled = this.selected === null;
  }

  confirmSelection() {
    if (!this.selected) {
      return;
    }

    this.onSelect(this.selected);
    this.close();
  }

  renderPagination(pagination) {
    this.pagination.replaceChildren();

    if (pagination.has_previous) {
      const previous = this.createPageButton("Previous", pagination.page - 1);

      this.pagination.append(previous);
    }

    const pageLabel = document.createElement("span");

    pageLabel.textContent = `Page ${pagination.page} of ${pagination.pages}`;

    this.pagination.append(pageLabel);

    if (pagination.has_next) {
      const next = this.createPageButton("Next", pagination.page + 1);

      this.pagination.append(next);
    }
  }

  createPageButton(label, page) {
    const button = document.createElement("button");

    button.type = "button";
    button.textContent = label;

    button.addEventListener("click", () => {
      this.page = page;
      this.loadFiles();
    });

    return button;
  }

  setLoading(loading) {
    this.loadingState.hidden = !loading;
    this.grid.hidden = loading;
  }

  getCsrfToken() {
    // picker.html carries the token, so uploads also work when the CSRF
    // cookie cannot be read by scripts (CSRF_COOKIE_HTTPONLY,
    // CSRF_USE_SESSIONS). The cookie is the fallback for older templates.
    const field = this.root.querySelector("[name=csrfmiddlewaretoken]");
    if (field?.value) {
      return field.value;
    }

    const cookie = document.cookie
      .split("; ")
      .find((row) => row.startsWith("csrftoken="));

    if (!cookie) {
      throw new Error("CSRF token was not found. Reload the page.");
    }

    return decodeURIComponent(cookie.split("=")[1]);
  }
}
