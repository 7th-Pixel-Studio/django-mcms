# MCMS Package Publishing Guide

This document defines the publishing workflow for distributing MCMS packages through PyPI. Packages are independently versioned and published while remaining developed within the `django-mcms` monorepo.

## 1. Publishing Strategy

- **Distribution:** PyPI.
- **Package management:** `uv`.
- **Source repository:** `django-mcms` monorepo.
- **Versioning:** Independent versioning for each package.
- **Initial release:** Manual publication after TestPyPI validation.
- **Future releases:** GitHub Actions with PyPI Trusted Publishing.

Packages must remain independently installable without requiring the MCMS monorepo.

## 2. Pre-release Audit

Before publishing, verify each package's `pyproject.toml` and source structure.

- [ ] Distribution name and version are correct.
- [ ] Package description and README are configured.
- [ ] Python compatibility is declared correctly.
- [ ] Dependencies reference published distributions.
- [ ] Build configuration is valid.
- [ ] Package source files are included in the distribution.
- [ ] License information is configured.
- [ ] Workspace source overrides do not interfere with external builds.
- [ ] Package tests pass.
- [ ] Ruff and mypy checks pass where applicable.

## 3. Versioning

Packages are versioned independently.

- Use `0.1.0` for initial public releases where APIs are not yet stable.
- Increment versions according to the changes made to each package.
- Do not reuse a published version.
- Ensure package dependency constraints are compatible with the versions being released.

## 4. Build Distributions

From the repository root, build the workspace packages without relying on workspace source overrides.

```bash
uv build --all-packages --no-sources
uv build apps/mcms --no-sources
```

Verify that both wheel (`.whl`) and source distribution (`.tar.gz`) artifacts are generated for every package intended for publication.

## 5. Validate the Distributions

Before publication:

- [ ] Confirm all packages build successfully.
- [ ] Inspect generated distributions where necessary.
- [ ] Install built packages in an isolated environment outside the workspace.
- [ ] Verify package imports.
- [ ] Verify package dependencies resolve correctly.
- [ ] Confirm the packages do not rely on local workspace source overrides.

## 6. TestPyPI Publication

Test the publishing process using TestPyPI before publishing to the production registry.

1. Configure TestPyPI publishing credentials.
2. Publish the distributions to TestPyPI.
```bash
export UV_PUBLISH_TOKEN="pypi-YOUR_TESTPYPI_TOKEN"
uv publish --publish-url https://test.pypi.org/legacy/
uv publish apps/mcms/dist/* --publish-url https://test.pypi.org/legacy/
```
3. Create an isolated test environment.
```bash
mkdir ~/mcms-package-validation`
cd ~/mcms-package-validation`
uv init --bare`
uv venv`
```
4. Install the packages from TestPyPI.
```bash
uv pip install \
    --python .venv/bin/python \
    --index-url https://test.pypi.org/simple/ \
    --extra-index-url https://pypi.org/simple/ \
    django-mcms

uv pip install \
    --python .venv/bin/python \
    --index-url https://test.pypi.org/simple/ \
    --extra-index-url https://pypi.org/simple/ \
    mcms-core \
    mcms-content \
    mcms-data \
    mcms-design \
    mcms-files \
    mcms-render \
    mcms-components \
    mcms-templates \
    mcms-layouts \
    mcms-pages \
    mcms-editor \
    mcms-plugins
```
5. Verify imports and dependencies.
```bash
#Confirm Installed Packages
uv pip list --python .venv/bin/python

#Test Package Imports
uv run --no-project -- python -c "
import mcms_core
import mcms_content
import mcms_data
import mcms_design
import mcms_files
import mcms_render
import mcms_components
import mcms_templates
import mcms_layouts
import mcms_pages

print('MCMS packages imported successfully.')
"

# Verify dependency and workspace independence
# Should show the files in virtual environment rather than project root
uv run --no-project -- python -c "
import mcms_core
print(mcms_core.__file__)
"
```

5. Verify basic functionality
```bash
uv run python apps/mcms/verify.py
```

6. Unset environment variables
`unset UV_PUBLISH_TOKEN`

TestPyPI is a separate registry and does not share packages or accounts with production PyPI.

## 7. PyPI Publication

After TestPyPI validation:

1. Confirm package versions and dependency constraints.
2. Publish packages in dependency order.
```bash
export UV_PUBLISH_TOKEN="pypi-YOUR_TESTPYPI_TOKEN"
uv publish 
uv publish apps/mcms/dist/*
```
3. Publish the wheel and source distribution for each package.
4. Verify the published package pages and distribution files on PyPI.
```bash
uv init --bare mcms-release-check
cd mcms-release-check

uv venv
```
5. Install the published packages in an isolated environment.
```bash
uv pip install \
    --python .venv/bin/python \
    --index-url https://pypi.org/simple/ \
    django-mcms

.venv/bin/python -c "import mcms; print(mcms.__file__)"
```
6. Verify package imports and dependency resolution.
6. Clean up your credentials
`unset UV_PUBLISH_TOKEN`

Use `uv publish` for publication. For initial manual releases, use appropriately scoped publishing credentials.

## 8. Release Automation

After the initial releases have been validated, configure GitHub Actions for automated publishing.

- Run tests and quality checks before publishing.
- Build and validate distributions.
- Publish through PyPI Trusted Publishing using OIDC.
- Avoid long-lived publishing tokens where Trusted Publishing is available.
- Ensure publishing permissions are restricted to the publishing job.

## 9. Release Checklist

- [ ] Package changes are committed and pushed.
- [ ] Package versions are updated.
- [ ] Tests and quality checks pass.
- [ ] Distributions build successfully.
- [ ] Builds are verified outside the workspace.
- [ ] TestPyPI validation is completed where applicable.
- [ ] Packages are published to PyPI.
- [ ] Published distributions are verified.
- [ ] Release documentation or notes are updated where applicable.

---

**Principle:** Every published MCMS package must be independently installable, correctly versioned, and verified outside the development workspace.
