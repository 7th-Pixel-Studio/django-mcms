from mcms_data.exceptions import RuntimeContextError

class RuntimeDataContext:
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