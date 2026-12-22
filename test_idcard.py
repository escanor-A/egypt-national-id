"""Tests for the national ID reader. No network needed.

    python -m unittest -v test_idcard
"""

import unittest
from datetime import date

from idcard import age_on, normalise, parse


class NormaliseTests(unittest.TestCase):
    def test_arabic_digits_become_plain(self):
        self.assertEqual(normalise("٢٩٠٠١٠١٠١٢٣٤٥٦"), "29001010123456")

    def test_spaces_are_dropped(self):
        self.assertEqual(normalise("2900 1010 1234 56"), "29001010123456")


class ParseTests(unittest.TestCase):
    def test_a_1990_number(self):
        result = parse("29001010123456", today=date(2026, 12, 22))
        self.assertEqual(result["born"], "1990-01-01")
        self.assertEqual(result["age"], 36)
        self.assertEqual(result["governorate"], "Cairo")

    def test_a_2000_number(self):
        self.assertEqual(parse("30001010123456", today=date(2026, 12, 22))["born"], "2000-01-01")

    def test_odd_thirteenth_digit_is_male(self):
        self.assertEqual(parse("29001010123456", today=date(2026, 12, 22))["sex"], "male")

    def test_even_thirteenth_digit_is_female(self):
        self.assertEqual(parse("29001010123446", today=date(2026, 12, 22))["sex"], "female")

    def test_alexandria(self):
        self.assertEqual(parse("29001010212345", today=date(2026, 12, 22))["governorate"], "Alexandria")

    def test_born_abroad(self):
        self.assertEqual(parse("29001018812345", today=date(2026, 12, 22))["governorate"], "Born outside Egypt")

    def test_wrong_length(self):
        with self.assertRaises(ValueError):
            parse("2900101012345")

    def test_bad_century(self):
        with self.assertRaises(ValueError):
            parse("19001010123456")

    def test_impossible_date(self):
        with self.assertRaises(ValueError):
            parse("29002300123456")

    def test_future_date(self):
        with self.assertRaises(ValueError):
            parse("39901010123456", today=date(2026, 12, 22))

    def test_unknown_governorate(self):
        with self.assertRaises(ValueError):
            parse("29001019912345", today=date(2026, 12, 22))


class AgeTests(unittest.TestCase):
    def test_before_the_birthday(self):
        self.assertEqual(age_on(date(2000, 12, 31), date(2026, 12, 30)), 25)

    def test_on_the_birthday(self):
        self.assertEqual(age_on(date(2000, 12, 31), date(2026, 12, 31)), 26)


if __name__ == "__main__":
    unittest.main()
