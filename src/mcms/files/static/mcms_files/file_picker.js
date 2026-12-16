window.MCMSFilePicker = null;

document.addEventListener("DOMContentLoaded", () => {
  const preview = document.getElementById("mcms-file-picker-preview");
  const url = preview.dataset.filePickerUrl;
  const name = preview.dataset.filePickerName;
  const category = preview.dataset.filePickerCategory;
  const file = {
    url,
    name,
    category,
  };
  renderFilePreview(preview, file);
});

document.addEventListener("click", (event) => {
  const preview = document.getElementById("mcms-file-picker-preview");
  const trigger = event.target.closest("[data-file-picker-trigger]");

  if (!trigger) {
    return;
  }

  const targetId = trigger.dataset.filePickerTarget;
  const category = trigger.dataset.filePickerCategory ?? null;

  const input = document.getElementById(targetId);

  if (!input) {
    console.error(`MCMS File Picker target input "${targetId}" was not found.`);

    return;
  }

  if (window.MCMSFilePicker === null) {
    window.MCMSFilePicker = new FilePicker({
      url: "/admin/files/picker/",
      category: "image",

      onSelect(file) {
        input.value = file.url;

        renderFilePreview(preview, file);

        // Make Django/admin aware that the field changed.
        input.dispatchEvent(new Event("change", { bubbles: true }));
      },
    });
  }

  window.MCMSFilePicker.open();
});

function getFileCategoryLabel(category) {
  switch (category) {
    case "document":
      return "DOC";

    case "video":
      return "VIDEO";

    case "audio":
      return "AUDIO";

    case "other":
    default:
      return "FILE";
  }
}

function renderFilePreview(preview, file) {
  preview.textContent = "";

  if (file.category === "image") {
    const image = document.createElement("img");

    image.className = "mcms-file-picker-field__image";
    image.src = file.url;
    image.alt = file.name;

    preview.appendChild(image);

    return;
  }

  const thumbnail = document.createElement("div");

  thumbnail.className =
    "mcms-file-picker-field__thumbnail" +
    ` mcms-file-picker-field__thumbnail--${file.category}`;

  const label = document.createElement("span");

  label.className = "mcms-file-picker-field__thumbnail-label";
  label.textContent = file.category.toUpperCase();

  thumbnail.appendChild(label);
  preview.appendChild(thumbnail);
}
