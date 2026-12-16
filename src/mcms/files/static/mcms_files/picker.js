class FilePicker {
  constructor(options = {}) {
    this.url = options.url;
    this.category = options.category ?? null;
    this.multiple = options.multiple ?? false;
    this.onSelect = options.onSelect ?? (() => {});
    this.uploadUrl = options.uploadUrl;

    this.page = 1;
    this.search = "";
    this.selected = null;
    this.files = null;

    this.root = document.getElementById("mcms-file-picker");

    if (!this.root) {
      throw new Error("MCMS File Picker root element was not found.");
    }

    this.grid = this.root.querySelector(".mcms-file-picker__grid");

    this.searchInput = this.root.querySelector(".mcms-file-picker__search");

    this.categories = this.root.querySelector(".mcms-file-picker__categories");

    this.selectButton = this.root.querySelector("[data-file-picker-select]");

    this.pagination = this.root.querySelector(".mcms-file-picker__pagination");

    this.emptyState = this.root.querySelector(".mcms-file-picker__empty");

    this.loadingState = this.root.querySelector(".mcms-file-picker__loading");

    this.uploadButton = this.root.querySelector("[data-file-picker-upload]");

    this.uploadInput = this.root.querySelector(
      "[data-file-picker-upload-input]",
    );

    this.bindEvents();
    this.renderCategories();
  }

  bindEvents() {
    this.searchInput.addEventListener("input", this.handleSearch.bind(this));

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

    this.setLoading(true);

    try {
      const response = await fetch(this.uploadUrl, {
        method: "POST",
        body: formData,
        headers: {
          "X-CSRFToken": this.getCsrfToken(),
        },
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error ?? "The file could not be uploaded.");
      }

      const uploadedFile = data.file;

      this.addUploadedFile(uploadedFile);
      this.select(uploadedFile);
    } catch (error) {
      console.error("MCMS File Picker upload failed:", error);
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

    params.set("page", this.page);

    try {
      const response = await fetch(`${this.url}?${params}`);

      if (!response.ok) {
        throw new Error(`File picker request failed: ${response.status}`);
      }

      const data = await response.json();

      this.renderFiles(data.results);
      this.renderPagination(data.pagination);
    } catch (error) {
      console.error(error);
    } finally {
      this.setLoading(false);
    }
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
      image.alt = file.name;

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
    const cookie = document.cookie
      .split("; ")
      .find((row) => row.startsWith("csrftoken="));

    if (!cookie) {
      throw new Error("CSRF token was not found.");
    }

    return decodeURIComponent(cookie.split("=")[1]);
  }
}
