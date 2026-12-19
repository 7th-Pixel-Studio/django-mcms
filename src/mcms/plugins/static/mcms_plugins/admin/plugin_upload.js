document.addEventListener("DOMContentLoaded", () => {
  const dropzone = document.getElementById("mcms-plugin-upload-dropzone");

  const input = document.getElementById("id_upload");

  const selection = document.getElementById("mcms-plugin-upload-selection");

  const fileList = document.getElementById("mcms-plugin-upload-file-list");

  if (!dropzone || !input || !selection || !fileList) {
    return;
  }

  /*
   * Open the native file picker when the
   * dropzone is clicked.
   */

  dropzone.addEventListener("click", (event) => {
    /*
     * Don't trigger the picker twice when
     * the actual input is clicked.
     */

    if (event.target === input) {
      return;
    }

    input.click();
  });

  /*
   * Allow keyboard users to open the picker.
   */

  dropzone.addEventListener("keydown", (event) => {
    if (event.key !== "Enter" && event.key !== " ") {
      return;
    }

    event.preventDefault();

    input.click();
  });

  /*
   * Update the selected-file list whenever
   * the native input changes.
   */

  input.addEventListener("change", updateSelection);

  /*
   * Dragging files into the dropzone.
   */

  dropzone.addEventListener("dragenter", handleDragEnter);

  dropzone.addEventListener("dragover", handleDragOver);

  dropzone.addEventListener("dragleave", handleDragLeave);

  dropzone.addEventListener("drop", handleDrop);

  function handleDragEnter(event) {
    event.preventDefault();

    dropzone.classList.add("mcms-plugin-upload__dropzone--active");
  }

  function handleDragOver(event) {
    event.preventDefault();

    /*
     * Explicitly tell the browser that dropping
     * files is allowed.
     */

    event.dataTransfer.dropEffect = "copy";

    dropzone.classList.add("mcms-plugin-upload__dropzone--active");
  }

  function handleDragLeave(event) {
    event.preventDefault();

    /*
     * Ignore dragleave events caused by moving
     * between children inside the dropzone.
     */

    if (event.relatedTarget && dropzone.contains(event.relatedTarget)) {
      return;
    }

    dropzone.classList.remove("mcms-plugin-upload__dropzone--active");
  }

  function handleDrop(event) {
    event.preventDefault();

    dropzone.classList.remove("mcms-plugin-upload__dropzone--active");

    const files = event.dataTransfer.files;

    if (!files.length) {
      return;
    }

    /*
     * FileList is read-only, so use DataTransfer
     * to create a new FileList that can be assigned
     * to the input.
     */

    const dataTransfer = new DataTransfer();

    Array.from(files).forEach((file) => {
      dataTransfer.items.add(file);
    });

    input.files = dataTransfer.files;

    updateSelection();
  }

  function updateSelection() {
    fileList.replaceChildren();

    if (input.files.length === 0) {
      selection.hidden = true;
      return;
    }

    selection.hidden = false;

    Array.from(input.files).forEach((file) => {
      const item = document.createElement("li");

      const name = document.createElement("span");

      name.textContent = file.name;

      const size = document.createElement("small");

      size.textContent = formatFileSize(file.size);

      item.append(name, size);

      fileList.appendChild(item);
    });
  }

  function formatFileSize(size) {
    if (size < 1024) {
      return `${size} B`;
    }

    if (size < 1024 * 1024) {
      return `${(size / 1024).toFixed(1)} KB`;
    }

    if (size < 1024 * 1024 * 1024) {
      return `${(size / (1024 * 1024)).toFixed(1)} MB`;
    }

    return `${(size / (1024 * 1024 * 1024)).toFixed(1)} GB`;
  }
});
