# Development Procedures

## Documentation

All Documentation is provided in the docs/ folder

## Package Generation

1. Run Package Generator
   `uv run scripts/create-package.bat mcms-[package-name]`
2. Add Package to the Root Dependencies in pyproject.toml
   `dependencies = [ ..., "mcms-[package-name] ]`
3. Add Package to tool.uv.sources
   `[tool.uv.sources] mcms-[package-name] = { workspace = true }`
4. Run `uv sync`
5. Add it to INSTALLED_APPS in apps/mcms Django app
   `INSTALLED_APPS = [ ..., "mcms_core.apps.Mcms[package-class]"]`

## Testing

In the root directory, run:
`uv run pytest`

For specific packages, run:
`uv run pytest packages/[package-name]/tests`

## Migrations

In the root directory, run:
`uv run python apps/mcms/manage.py makemigrations [package_name]`
`uv run python apps/mcms/manage.py migrate`

## Checks

In the root directory, run:
`uv run python apps/mcms/manage.py check`

## Run Server Locally

In the root directory, run:
`uv run python apps/mcms/manage.py runserver`

## Production

Migrate existing project
`python manage.py migrate`

Load demo data
`python manage.py mcms_load_demo`
