"""The data visible to a node while it renders."""

from __future__ import annotations

from collections.abc import Mapping

from django.http import HttpRequest

from mcms.core.access import GUEST, Viewer
from mcms.data.exceptions import RuntimeContextError


class RuntimeDataContext:
    """
    Named values available to data expressions, in nested scopes.

    Each data context creates a child scope with one new name (``post``), so a
    node sees its own data and everything its ancestors loaded. The request is
    not a name: expressions cannot read it. The viewer
    (:class:`~mcms.core.access.Viewer`) is held the same way, for data
    sources that depend on who is looking; expressions read its fields as
    ``viewer``.
    """

    def __init__(
        self,
        values: Mapping[str, object] | None = None,
        parent: RuntimeDataContext | None = None,
        request: HttpRequest | None = None,
        viewer: Viewer | None = None,
    ) -> None:
        self._values: dict[str, object] = dict(values or {})
        self._parent = parent
        self._request = request
        self._viewer = viewer

    @property
    def viewer(self) -> Viewer:
        """The viewer, from this scope or the nearest parent (a guest if none)."""
        if self._viewer is not None:
            return self._viewer
        return self._parent.viewer if self._parent is not None else GUEST

    @property
    def request(self) -> HttpRequest | None:
        """The current request, from this scope or the nearest parent."""
        if self._request is not None:
            return self._request
        return self._parent.request if self._parent is not None else None

    @request.setter
    def request(self, value: HttpRequest | None) -> None:
        self._request = value

    def get(self, name: str) -> object:
        """
        Return the value of ``name`` from this scope or the nearest parent.

        Raises
        ------
        RuntimeContextError
            If no scope has ``name``.
        """
        if name in self._values:
            return self._values[name]
        if self._parent is not None:
            return self._parent.get(name)
        raise RuntimeContextError(f"'{name}' is not available.")

    def get_page(self, key: str) -> int:
        """
        Return the page number from the ``<key>_page`` URL parameter (default 1).

        Invalid or missing values give page 1.
        """
        request = self.request
        if request is None:
            return 1
        value = request.GET.get(f"{key}_page", "1")
        try:
            return max(int(value), 1)
        except (TypeError, ValueError):
            return 1

    def child(self, name: str, value: object) -> RuntimeDataContext:
        """Return a new scope below this one that adds ``name``."""
        return RuntimeDataContext(values={name: value}, parent=self)

    @property
    def values(self) -> dict[str, object]:
        """The names defined in this scope (not its parents)."""
        return self._values

    def __repr__(self) -> str:
        return f"RuntimeDataContext(values={self._values!r}, parent={self._parent!r})"

    __str__ = __repr__
