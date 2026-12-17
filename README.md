# Rendezvous barriers

Find the last of the earliest pairwise meetings. A dispatcher has a list of
available time slots, and so does each person on a team. For every person,
find the first shared slot with the dispatcher. This index returns the last
of those times and a bottleneck person, or identifies someone who cannot
meet at all.

It is a coverage query, not an appointment allocator. The dispatcher can
meet multiple people at once; no single common slot is required.

Python 3.10+, standard library only. Copy rendezvous.py into your project.

>>> from rendezvous import Schedules
>>> team = Schedules([[1, 3], [4], [3, 5], [2]])
>>> team.barrier([1, 3, 4], 0, 3)
Barrier(slot=4, partner=1)
>>> team.barrier([1, 3, 4])
Barrier(slot=None, partner=3)
>>> team.barrier([1, 3, 4], 2, 2) is None
True

Slots are integer identifiers, can be negative, and need not be consecutive.
Queries use a half-open slice of the team. The smallest absolute index wins
ties, including among unreachable people. The empty slice has no barrier.

A dictionary maps each distinct slot to a bit mask of participating people.
Scan the dispatcher's distinct slots in increasing order and remove available
people from an unresolved mask. The set removed on the last step supplies the
witness. For S caller entries and a group of size N, a query costs O(S log S)
for sorting and at most S operations on N-bit masks. Column storage can reach
O(NT) bits for T distinct slots, plus Python metadata. For very sparse groups
with many distinct slots, separate per-person sets may use less memory.

Run python -m unittest -q and python -m doctest README.md. Tests include
12,288 exhaustive small slice queries and 1,200 seeded larger comparisons.
MIT license.
