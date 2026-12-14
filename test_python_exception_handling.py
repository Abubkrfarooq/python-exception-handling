"""Tests for the reusable helpers in python_exception_handling.py.

Run with:  python -m unittest -v
"""

import unittest

import python_exception_handling as demo


class TestStudents(unittest.TestCase):
    def test_known_student(self):
        self.assertEqual(demo.find_student(101), "Ayesha")

    def test_roll_number_must_be_a_number(self):
        with self.assertRaises(demo.InvalidInput) as ctx:
            demo.find_student("abc")
        self.assertEqual(ctx.exception.status, 400)

    def test_unknown_student(self):
        with self.assertRaises(demo.MissingRecord) as ctx:
            demo.find_student(999)
        self.assertEqual(ctx.exception.status, 404)


class TestAgeValidation(unittest.TestCase):
    def test_reasonable_age(self):
        self.assertEqual(demo.validate_age("27"), 27)

    def test_words_are_refused(self):
        with self.assertRaises(demo.InvalidInput):
            demo.validate_age("twenty")

    def test_unrealistic_age_is_refused(self):
        with self.assertRaises(demo.InvalidInput):
            demo.validate_age("300")


class TestHelpers(unittest.TestCase):
    def test_marks_percentage(self):
        self.assertEqual(demo.marks_percentage("550"), 50.0)
        self.assertIsNone(demo.marks_percentage("nine"))
        self.assertIsNone(demo.marks_percentage(None))

    def test_both_lookup_styles_agree(self):
        menu = {"chai": 80}
        self.assertEqual(demo.price_of(menu, "coffee"),
                         demo.price_of_checked(menu, "coffee"))

    def test_missing_json_file_returns_none(self):
        self.assertIsNone(demo.read_json_safely("no-such-data.json"))

    def test_retry_recovers(self):
        demo.retry_demo()  # succeeds, and can be run again
        demo.retry_demo()


if __name__ == "__main__":
    unittest.main()
