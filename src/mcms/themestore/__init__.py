"""
The theme store (M14): reviewed themes from ``7th-Pixel-Studio/mcms-theme-store``.

A theme package is a folder (one per GitHub repository) holding a
``manifest.json``, the theme, and the layouts and pages of its starter (see
:mod:`mcms.themestore.package`). MCMS installs a store release at its pinned
commit after checking that its files are exactly the ones reviewed, keeps
each version as its own theme, and can load a release's starter into any
site without overwriting anything.
"""
