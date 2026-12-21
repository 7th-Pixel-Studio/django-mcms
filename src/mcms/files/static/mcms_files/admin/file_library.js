document.addEventListener("DOMContentLoaded", () => {
  const selectAll = document.getElementById("mcms-file-select-all");
  const deleteButton = document.getElementById("mcms-file-delete-selected");
  // Only shown to users who may change files.
  const moveButton = document.getElementById("mcms-file-move-selected");

  const checkboxes = Array.from(
    document.querySelectorAll(".mcms-file-card__checkbox"),
  );

  function updateSelectionState() {
    const selected = checkboxes.filter((checkbox) => checkbox.checked);

    deleteButton.disabled = selected.length === 0;
    if (moveButton) {
      moveButton.disabled = selected.length === 0;
    }

    if (selected.length === 0) {
      selectAll.checked = false;
      selectAll.indeterminate = false;
      return;
    }

    if (selected.length === checkboxes.length) {
      selectAll.checked = true;
      selectAll.indeterminate = false;
      return;
    }

    selectAll.checked = false;
    selectAll.indeterminate = true;
  }

  selectAll.addEventListener("change", () => {
    for (const checkbox of checkboxes) {
      checkbox.checked = selectAll.checked;
    }

    updateSelectionState();
  });

  for (const checkbox of checkboxes) {
    checkbox.addEventListener("change", updateSelectionState);
  }

  updateSelectionState();
});
