"""
Seed bundles: optional starter content that can be loaded into a site.

A bundle is a folder with a ``manifest.json`` and the theme, layouts and pages
it lists. Bundles are found in ``mcms/seeds/bundles/`` (bundles shipped with
MCMS) and in every folder listed in the ``MCMS_SEED_DIRS`` setting. Load one
with ``python manage.py mcms_seed load <identifier>``.

See :mod:`mcms.seeds.bundle` for the manifest format and
:mod:`mcms.seeds.loader` for how loading works.
"""
