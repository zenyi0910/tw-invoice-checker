"""Offline tests for the prize-matching logic (no network needed)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tw_invoice_checker import (  # noqa: E402
    WinningNumbers,
    check_invoice,
    check_last_three,
    normalize_invoice,
    parse_winning_numbers,
)

WINNING = WinningNumbers(
    special="97606522",
    grand="76160702",
    first=["02096005", "28745017", "76740352"],
    period="115年9-10月",
)


class TestCheckInvoice(unittest.TestCase):
    def test_special_prize(self):
        result = check_invoice("97606522", WINNING)
        self.assertEqual(result.prize_zh, "特別獎")
        self.assertEqual(result.amount, 10_000_000)

    def test_grand_prize(self):
        result = check_invoice("76160702", WINNING)
        self.assertEqual(result.prize_zh, "特獎")
        self.assertEqual(result.amount, 2_000_000)

    def test_first_prize(self):
        result = check_invoice("28745017", WINNING)
        self.assertEqual(result.prize_zh, "頭獎")
        self.assertEqual(result.amount, 200_000)

    def test_second_prize_last_seven(self):
        result = check_invoice("18745017", WINNING)
        self.assertEqual(result.prize_zh, "二獎")
        self.assertEqual(result.amount, 40_000)

    def test_sixth_prize_last_three(self):
        result = check_invoice("99999017", WINNING)
        self.assertEqual(result.prize_zh, "六獎")
        self.assertEqual(result.amount, 200)

    def test_no_prize(self):
        self.assertIsNone(check_invoice("11111111", WINNING))

    def test_prefix_letters_are_stripped(self):
        result = check_invoice("AB-28745017", WINNING)
        self.assertEqual(result.prize_zh, "頭獎")

    def test_invalid_length_raises(self):
        with self.assertRaises(ValueError):
            check_invoice("12345", WINNING)


class TestCheckLastThree(unittest.TestCase):
    def test_hit(self):
        self.assertEqual(check_last_three("017", WINNING), ["28745017"])

    def test_miss(self):
        self.assertEqual(check_last_three("999", WINNING), [])

    def test_invalid_length_raises(self):
        with self.assertRaises(ValueError):
            check_last_three("01", WINNING)


class TestNormalize(unittest.TestCase):
    def test_strips_non_digits(self):
        self.assertEqual(normalize_invoice(" ab 1234-5678 "), "12345678")


class TestParse(unittest.TestCase):
    def test_parse_sample_page(self):
        html = """
        <h1>115年9-10月期統一發票中獎號碼</h1>
        <table>
          <tr><td>特別獎</td><td>97606522</td></tr>
          <tr><td>特獎</td><td>76160702</td></tr>
          <tr><td>頭獎</td><td>02096005 28745017 76740352</td></tr>
        </table>
        """
        winning = parse_winning_numbers(html)
        self.assertEqual(winning.special, "97606522")
        self.assertEqual(winning.grand, "76160702")
        self.assertEqual(winning.first, ["02096005", "28745017", "76740352"])
        self.assertEqual(winning.period, "115年9-10月")


if __name__ == "__main__":
    unittest.main()
