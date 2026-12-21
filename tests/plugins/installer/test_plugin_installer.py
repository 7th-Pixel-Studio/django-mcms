"""Tests for MCMS plugin installation."""

import json
import shutil
import stat
import zipfile
from pathlib import Path

import pytest

from mcms.plugins.exceptions import (
    PluginAlreadyInstalledError,
    PluginInstallationError,
)
from mcms.plugins.installer import PluginInstaller


def create_archive(path, entries):
    """Create a ZIP archive from supplied entries."""

    with zipfile.ZipFile(path, "w") as archive:
        for name, content in entries:
            archive.writestr(name, content)


def create_zip_from_directory(source, destination):
    """Create a ZIP archive preserving the plugin root."""

    with zipfile.ZipFile(destination, "w") as archive:
        for path in source.rglob("*"):
            if path.is_file():
                archive.write(
                    path,
                    path.relative_to(source).as_posix(),
                )


def test_install_directory(plugin_directory, tmp_path):
    """Install a plugin from a directory."""

    root = tmp_path / "installed"

    plugin = PluginInstaller(root).install(plugin_directory).plugin

    assert plugin.identifier == "example"

    assert (root / "example" / "1.0.0" / "plugin.json").is_file()


def test_install_zip(plugin_directory, tmp_path):
    """Install a plugin from a ZIP archive."""

    archive_path = tmp_path / "example.zip"

    create_zip_from_directory(
        plugin_directory,
        archive_path,
    )

    root = tmp_path / "installed"

    plugin = PluginInstaller(root).install(archive_path).plugin

    assert plugin.identifier == "example"

    assert (root / "example" / "1.0.0" / "templates" / "example.json").is_file()


def test_reject_duplicate_installation(
    plugin_directory,
    tmp_path,
):
    """The same plugin version cannot be installed twice."""

    installer = PluginInstaller(tmp_path / "installed")

    installer.install(plugin_directory)

    with pytest.raises(PluginAlreadyInstalledError):
        installer.install(plugin_directory)


def test_reject_zip_path_traversal(tmp_path):
    """ZIP extraction cannot escape the staging directory."""

    archive_path = tmp_path / "unsafe.zip"

    create_archive(
        archive_path,
        [("../outside.txt", "malicious")],
    )

    root = tmp_path / "installed"

    with pytest.raises(
        PluginInstallationError,
        match="Unsafe ZIP path",
    ):
        PluginInstaller(root).install(archive_path)

    assert not (tmp_path / "outside.txt").exists()


def test_reject_zip_symlink(tmp_path):
    """ZIP archives cannot install symbolic links."""

    archive_path = tmp_path / "symlink.zip"

    with zipfile.ZipFile(archive_path, "w") as archive:
        info = zipfile.ZipInfo("malicious")

        info.create_system = 3
        info.external_attr = (stat.S_IFLNK | 0o777) << 16

        archive.writestr(
            info,
            "../../outside.txt",
        )

    with pytest.raises(
        PluginInstallationError,
        match="Unsupported ZIP entry type",
    ):
        PluginInstaller(tmp_path / "installed").install(archive_path)


def test_reject_file_directory_collision(tmp_path):
    """A ZIP cannot define a file and a child beneath it."""

    archive_path = tmp_path / "collision.zip"

    create_archive(
        archive_path,
        [
            ("plugin", "file"),
            ("plugin/child.txt", "child"),
        ],
    )

    with pytest.raises(
        PluginInstallationError,
        match="collision",
    ):
        PluginInstaller(tmp_path / "installed").install(archive_path)


def test_reject_excessive_file_count(tmp_path):
    """An archive cannot contain excessive entries."""

    archive_path = tmp_path / "large.zip"

    with zipfile.ZipFile(archive_path, "w") as archive:
        for index in range(1001):
            archive.writestr(
                f"file_{index}.txt",
                "x",
            )

    with pytest.raises(PluginInstallationError):
        PluginInstaller(tmp_path / "installed").install(archive_path)


def test_reject_oversized_archive(tmp_path):
    """Oversized uncompressed files are rejected."""

    archive_path = tmp_path / "large.zip"

    with zipfile.ZipFile(archive_path, "w") as archive:
        archive.writestr(
            "large.txt",
            "x" * (20 * 1024 * 1024 + 1),
            compress_type=zipfile.ZIP_STORED,
        )

    with pytest.raises(
        PluginInstallationError,
        match="size limit",
    ):
        PluginInstaller(tmp_path / "installed").install(archive_path)


def test_reject_malformed_plugin_archive(tmp_path):
    """A ZIP without a valid manifest is rejected."""

    archive_path = tmp_path / "invalid.zip"

    create_archive(
        archive_path,
        [("plugin.json", "{invalid")],
    )

    with pytest.raises(PluginInstallationError):
        PluginInstaller(tmp_path / "installed").install(archive_path)


def test_failed_installation_leaves_no_plugin(
    tmp_path,
):
    """Failed installations must not publish partial plugins."""

    source = tmp_path / "invalid"
    source.mkdir()

    (source / "plugin.json").write_text("{invalid")

    root = tmp_path / "installed"

    with pytest.raises(PluginInstallationError):
        PluginInstaller(root).install(source)

    assert not (root / "invalid").exists()

    assert not list((root / ".staging").iterdir())


def test_reject_directory_symlink(
    plugin_directory,
    tmp_path,
):
    """Local plugin directories cannot contain symlinks."""

    outside = tmp_path / "outside.txt"
    outside.write_text("external")

    (plugin_directory / "malicious.txt").symlink_to(outside)

    with pytest.raises(PluginInstallationError):
        PluginInstaller(tmp_path / "installed").install(plugin_directory)


def test_reject_non_zip_file(tmp_path):
    """Arbitrary files cannot be installed."""

    source = tmp_path / "plugin.txt"
    source.write_text("not a plugin")

    with pytest.raises(PluginInstallationError):
        PluginInstaller(tmp_path / "installed").install(source)


def test_interrupted_publish_does_not_leave_version(
    plugin_directory,
    tmp_path,
    monkeypatch,
):
    """A failed atomic publish must not leave a partial version."""

    installer = PluginInstaller(tmp_path / "installed")

    def fail_rename(source, destination):
        raise OSError("Simulated disk failure")

    monkeypatch.setattr(
        Path,
        "rename",
        fail_rename,
    )

    with pytest.raises(PluginInstallationError):
        installer.install(plugin_directory)

    assert not (installer.root / "example" / "1.0.0").exists()

    assert not list(installer.root.glob("example/*.installing"))


# --- M6a: package checks, wrapped ZIPs, reserved identifiers, removal ------------

from mcms.plugins.exceptions import PluginPackageError  # noqa: E402
from tests.plugins.conftest import write_plugin, zip_directory  # noqa: E402


def test_install_returns_a_summary_with_a_stable_digest(tmp_path):
    source = write_plugin(tmp_path / "src")
    first = PluginInstaller(tmp_path / "a").install(source)
    second = PluginInstaller(tmp_path / "b").install(
        zip_directory(source, tmp_path / "p.zip")
    )

    assert first.summary.files == 4
    assert first.summary.digest == second.summary.digest
    assert first.path == (tmp_path / "a" / "example" / "1.0.0").resolve()


def test_a_zip_wrapped_in_one_folder_is_unwrapped(tmp_path):
    source = write_plugin(tmp_path / "src")
    archive = zip_directory(source, tmp_path / "wrapped.zip", prefix="example-main/")

    installed = PluginInstaller(tmp_path / "root").install(archive)

    assert (installed.path / "plugin.json").is_file()
    assert installed.plugin.identifier == "example"


def test_macos_clutter_is_left_out(tmp_path):
    source = write_plugin(tmp_path / "src")
    archive = zip_directory(source, tmp_path / "mac.zip")
    with zipfile.ZipFile(archive, "a") as zipped:
        zipped.writestr("__MACOSX/._plugin.json", "junk")
        zipped.writestr(".DS_Store", "junk")
        zipped.writestr("js/.DS_Store", "junk")

    installed = PluginInstaller(tmp_path / "root").install(archive)

    assert not (installed.path / "__MACOSX").exists()
    assert not (installed.path / ".DS_Store").exists()


def test_a_clone_can_be_checked_and_installed(tmp_path):
    """A plugin's git clone: its .git folder is left out, and the checksum
    is the one of the same files without it (as in GitHub's archives)."""
    source = write_plugin(tmp_path / "clone")
    (source / ".git" / "objects").mkdir(parents=True)
    (source / ".git" / "config").write_text("[core]")
    (source / ".git" / "objects" / "ab").write_bytes(b"\x00object")
    (source / "js" / ".git").write_text("gitdir: ../.git/modules/js")

    installed = PluginInstaller(tmp_path / "root").install(source)

    assert not (installed.path / ".git").exists()
    assert not (installed.path / "js" / ".git").exists()
    shutil.rmtree(source / ".git")
    (source / "js" / ".git").unlink()
    without = PluginInstaller(tmp_path / "root2").install(source)
    assert installed.summary.digest == without.summary.digest


def test_version_control_data_in_a_zip_is_left_out(tmp_path):
    source = write_plugin(tmp_path / "src")
    archive = zip_directory(source, tmp_path / "clone.zip")
    with zipfile.ZipFile(archive, "a") as zipped:
        zipped.writestr(".git/config", "[core]")
        zipped.writestr(".git/hooks/pre-commit", "#!/bin/sh")

    installed = PluginInstaller(tmp_path / "root").install(archive)

    assert not (installed.path / ".git").exists()


def test_a_plugin_in_a_folder_of_its_repository_is_pointed_out(tmp_path):
    repository = tmp_path / "repository"
    write_plugin(repository / "plugin")
    (repository / "README.md").write_text("The repository")

    with pytest.raises(PluginInstallationError, match="--path plugin"):
        PluginInstaller(tmp_path / "root").install(repository)

    installed = PluginInstaller(tmp_path / "root").install(
        repository, subdirectory="plugin"
    )
    assert installed.plugin.identifier == "example"


def test_other_repository_files_are_still_refused(tmp_path):
    source = write_plugin(tmp_path / "src")
    (source / ".gitignore").write_text("*.pyc")

    with pytest.raises(PluginInstallationError, match="not declared"):
        PluginInstaller(tmp_path / "root").install(source)


def test_undeclared_files_are_refused(tmp_path):
    source = write_plugin(tmp_path / "src")
    (source / "js" / "hidden.js").write_text("// not declared")

    with pytest.raises(PluginPackageError, match="hidden.js' is not declared"):
        PluginInstaller(tmp_path / "root").install(source)
    assert not (tmp_path / "root" / "example").exists()


@pytest.mark.parametrize("name", ["setup.py", "server/app.py", "index.html", "run.sh"])
def test_code_and_other_files_are_refused(tmp_path, name):
    source = write_plugin(tmp_path / "src")
    (source / name).parent.mkdir(parents=True, exist_ok=True)
    (source / name).write_text("print('hi')")

    with pytest.raises(PluginPackageError, match="not declared"):
        PluginInstaller(tmp_path / "root").install(source)


def test_documentation_files_are_allowed(tmp_path):
    source = write_plugin(tmp_path / "src")
    for name in ("README.md", "LICENSE", "CHANGELOG.md"):
        (source / name).write_text("text")

    installed = PluginInstaller(tmp_path / "root").install(source)

    assert installed.summary.files == 7


def test_scripts_must_be_utf8(tmp_path):
    source = write_plugin(tmp_path / "src")
    (source / "js" / "example.js").write_bytes(b"\xff\xfe\x00bad")

    with pytest.raises(PluginPackageError, match="not UTF-8"):
        PluginInstaller(tmp_path / "root").install(source)


def test_templates_must_be_valid_mcms_templates(tmp_path):
    source = write_plugin(tmp_path / "src")
    (source / "templates" / "example.json").write_text('{"name": "no tree"}')

    with pytest.raises(PluginPackageError, match="not a valid MCMS template"):
        PluginInstaller(tmp_path / "root").install(source)


def test_template_values_must_suit_their_components(tmp_path):
    """A template that could not be added in the editor is refused at install."""
    from mcms.render.node import RenderNode
    from mcms.render.tree import RenderTree
    from mcms.templates.definition import TemplateDefinition
    from mcms.templates.enums import TemplateKind
    from mcms.templates.serialization import TemplateSerializer

    source = write_plugin(tmp_path / "src")
    # An alert needs a data-key; an unknown component is refused too.
    for root in (RenderNode("alert", {}), RenderNode("no_such_component", {})):
        (source / "templates" / "example.json").write_text(
            TemplateSerializer().to_json(
                TemplateDefinition(
                    identifier="example_card",
                    name="Example card",
                    kind=TemplateKind.COMPONENT,
                    tree=RenderTree(root=root),
                )
            )
        )

        with pytest.raises(PluginPackageError, match="not a valid MCMS template"):
            PluginInstaller(tmp_path / "root").install(source)


def test_resources_must_have_the_right_extension(tmp_path):
    source = write_plugin(tmp_path / "src")
    (source / "js" / "example.py").write_text("print(1)")
    manifest = json.loads((source / "plugin.json").read_text())
    manifest["js"] = ["example.py"]
    (source / "plugin.json").write_text(json.dumps(manifest))
    (source / "js" / "example.js").unlink()

    with pytest.raises(PluginInstallationError, match="must end with .js"):
        PluginInstaller(tmp_path / "root").install(source)


def test_reserved_identifiers_are_refused(tmp_path):
    source = write_plugin(tmp_path / "src", identifier="mcms_popup")

    with pytest.raises(PluginInstallationError, match="ships with MCMS"):
        PluginInstaller(tmp_path / "root", reserved={"mcms_popup"}).install(source)


def test_a_zip_without_plugin_json_is_explained(tmp_path):
    archive = tmp_path / "empty.zip"
    with zipfile.ZipFile(archive, "w") as zipped:
        zipped.writestr("a/README.md", "x")
        zipped.writestr("b/README.md", "x")

    with pytest.raises(PluginInstallationError, match="no plugin.json"):
        PluginInstaller(tmp_path / "root").install(archive)


def test_remove_one_version_or_all(tmp_path):
    installer = PluginInstaller(tmp_path / "root")
    installer.install(write_plugin(tmp_path / "v1"))
    installer.install(write_plugin(tmp_path / "v2", version="1.1.0"))

    installer.remove("example", "1.0.0")
    assert not (installer.root / "example" / "1.0.0").exists()
    assert (installer.root / "example" / "1.1.0").exists()

    installer.remove("example")
    assert not (installer.root / "example").exists()
    installer.remove("example")  # nothing left: no error


@pytest.mark.parametrize(
    ("identifier", "version"), [("../x", None), ("example", "../../x"), ("Ex", None)]
)
def test_remove_refuses_paths_outside_the_root(tmp_path, identifier, version):
    with pytest.raises(PluginInstallationError):
        PluginInstaller(tmp_path / "root").remove(identifier, version)


def test_remove_refuses_links(tmp_path):
    installer = PluginInstaller(tmp_path / "root")
    outside = tmp_path / "outside"
    outside.mkdir()
    (installer.root / "example").symlink_to(outside, target_is_directory=True)

    with pytest.raises(PluginInstallationError, match="link"):
        installer.remove("example")
    assert outside.exists()
