"""
Global pytest configuration for django-mcms.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DJANGO_PROJECT = ROOT / "apps" / "mcms"

sys.path.insert(0, str(DJANGO_PROJECT))
