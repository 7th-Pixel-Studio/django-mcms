"""
Sites for django-mcms: several websites from one installation.

Sites themselves are Django's ``django.contrib.sites`` records (a domain and a
name). This sub-package adds MCMS settings per site, which theme the site uses
and which editors may change its pages and layouts, and the helpers that find
the current site for a request.

Pages and layouts belong to one site. Themes, plugins and media are shared by
all sites. See ADR-017.
"""
