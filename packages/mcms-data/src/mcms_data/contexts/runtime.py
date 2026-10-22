from mcms_data.exceptions import RuntimeContextError

from django.http import HttpRequest

class RuntimeDataContext:
    request: HttpRequest #TODO: Identify how django will pass request values to this variable
    
    def __init__(
        self,
        values: dict[str, object] | None = None,
        parent: "RuntimeDataContext | None" = None,
    ) -> None:
        self._values = values or {}
        self._parent = parent

    def get(self, name: str) -> object:
        if name in self._values:
            return self._values[name]

        if self._parent is not None:
            return self._parent.get(name)

        raise RuntimeContextError(name)

    def get_page(
        self,
        key: str,
    ) -> int:
        try:
            value = self.request.GET.get(
                f"{key}_page",
                "1",
            )
        except AttributeError:
            return 1

        try:
            page = int(value)
        except ValueError:
            return RuntimeContextError("Page Value must be a valid integer")

        return max(page, 1)

    def child(
        self,
        name: str,
        value: object,
    ) -> "RuntimeDataContext":
        return RuntimeDataContext(
            values={name: value},
            parent=self,
        )

    @property
    def values(self):
        return self._values

    def __str__(self):
        return str({
            "values": self._values,
            "parent": self._parent
        })

    def __repr__(self):
            return str({
                "values": self._values,
                "parent": self._parent
            })