"""Worst pairwise first meeting, with a concrete bottleneck participant."""
from __future__ import annotations

from dataclasses import dataclass
from collections.abc import Iterable


@dataclass(frozen=True, slots=True)
class Barrier:
    """A finite deadline, or None if partner can never meet the caller."""

    slot: int | None
    partner: int


def _time(x: int) -> int:
    if type(x) is not int:
        raise TypeError("slots must be integers")
    return x


class Schedules:
    """Inverted slot index for a fixed group of participants, in input order.

    A query asks when every participant in a slice could individually have
    met the caller. Simultaneous use of a slot is permitted. Earliest meetings
    are computed separately: the group need not share a common slot.
    """

    def __init__(self, availability: Iterable[Iterable[int]]) -> None:
        self._columns: dict[int, int] = {}
        self._size = 0
        for j, slots in enumerate(availability):
            self._size += 1
            for t in slots:
                key = _time(t)
                self._columns[key] = self._columns.get(key, 0) | (1 << j)

    def __len__(self) -> int:
        return self._size

    def barrier(self, caller: Iterable[int], start: int = 0,
                stop: int | None = None) -> Barrier | None:
        """Return the last first-meeting, breaking ties by input order.

        The slice is half-open and must be valid. An empty slice returns None.
        If any included participant has no meeting, the earliest such index
        wins over every finite result. Slot identifiers can be negative.
        """
        if stop is None:
            stop = len(self)
        if type(start) is not int or type(stop) is not int:
            raise TypeError("slice bounds must be integers")
        if not 0 <= start <= stop <= len(self):
            raise ValueError("expected 0 <= start <= stop <= group size")
        if start == stop:
            return None
        todo = ((1 << (stop - start)) - 1) << start
        times = sorted({_time(t) for t in caller})
        for t in times:
            new = todo & self._columns.get(t, 0)
            todo ^= new
            if not todo:
                return Barrier(t, (new & -new).bit_length() - 1)
        return Barrier(None, (todo & -todo).bit_length() - 1)
