from dataclasses import dataclass


@dataclass(frozen=True)
class Breakpoint:
    identifier: str
    query: str
