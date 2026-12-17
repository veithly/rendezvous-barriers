import itertools
import random
import unittest

from rendezvous import Barrier, Schedules


def naive(group, caller, start, stop):
    last = None
    for i in range(start, stop):
        overlap = set(group[i]).intersection(caller)
        if not overlap:
            return Barrier(None, i)
        slot = min(overlap)
        if last is None or slot > last.slot:
            last = Barrier(slot, i)
    return last


class TestBarrier(unittest.TestCase):
    def test_distinct_meetings_and_ties(self):
        book = Schedules([[5, 4], [1], [4], [5, 1]])
        self.assertEqual(book.barrier([1, 4, 5]), Barrier(4, 0))
        self.assertEqual(book.barrier([1, 4, 5], 1, 4), Barrier(4, 2))
        self.assertEqual(book.barrier([4]), Barrier(None, 1))

    def test_sparse_identifiers(self):
        big = 10**100
        book = Schedules([[-big, big], [big]])
        self.assertEqual(book.barrier([big, -big, big]), Barrier(big, 1))
        self.assertEqual(book.barrier([-big, big], 0, 1), Barrier(-big, 0))

    def test_no_work(self):
        self.assertIsNone(Schedules([]).barrier([]))
        self.assertIsNone(Schedules([[]]).barrier([], 1, 1))
        self.assertEqual(Schedules([[5], []]).barrier([]), Barrier(None, 0))
        self.assertEqual(Schedules([[5], []]).barrier([5]), Barrier(None, 1))

    def test_invalid(self):
        with self.assertRaises(TypeError):
            Schedules([[1, False]])
        idx = Schedules([[1]])
        with self.assertRaises(TypeError):
            idx.barrier([1.0])
        with self.assertRaises(TypeError):
            idx.barrier([1], True)
        for a,b in [(-1, 1), (1, 0), (0, 2)]:
            with self.assertRaises(ValueError):
                idx.barrier([1], a, b)

    def test_exhaustive(self):
        choices = [tuple(x for x in range(3) if mask>>x & 1) for mask in range(8)]
        for group in itertools.product(choices, repeat=3):
            idx = Schedules(iter(group))
            for caller in choices:
                for a,b in ((0,3),(1,3),(0,2)):
                    self.assertEqual(idx.barrier(iter(caller), a, b),
                                     naive(group,caller,a,b))

    def test_large_indices(self):
        rng = random.Random(877)
        for _ in range(40):
            group = [rng.choices(range(-7,18), k=20) for _ in range(180)]
            idx = Schedules(group)
            for _ in range(30):
                a,b = sorted(rng.sample(range(181), 2))
                caller = rng.choices(range(-7,18), k=rng.randrange(20))
                self.assertEqual(idx.barrier(caller,a,b),naive(group,caller,a,b))
