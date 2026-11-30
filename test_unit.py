import unittest
from unittest.mock import MagicMock, patch
import services
import validators


class ValidatorUnitTests(unittest.TestCase):
    def test_strip_name(self):
        self.assertEqual(validators.validate_non_empty('  Анна  '), 'Анна')

    def test_empty_values(self):
        for value in ('', '   ', None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                validators.validate_non_empty(value)

    def test_grade_boundaries(self):
        for value in (0, 100, '85'):
            with self.subTest(value=value):
                self.assertEqual(validators.validate_grade(value), int(value))

    def test_grade_rejected(self):
        for value in (-1, 101, 'abc', None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                validators.validate_grade(value)

    def test_impossible_date(self):
        with self.assertRaises(ValueError):
            validators.validate_date('2025-02-29')

    def test_leap_year(self):
        self.assertEqual(str(validators.validate_date('2024-02-29')), '2024-02-29')


class ProgressUnitTests(unittest.TestCase):
    def calculate(self, rows):
        conn = MagicMock()
        conn.execute.return_value.fetchone.side_effect = rows
        with patch('services.get_conn', return_value=conn), patch('services._close_conn') as close:
            result = services.get_progress(7)
            close.assert_called_once_with(conn)
        return result, conn

    def test_missing_enrollment(self):
        value, conn = self.calculate([None])
        self.assertEqual(value, 0)
        self.assertEqual(conn.execute.call_count, 1)

    def test_no_lessons(self):
        value, _ = self.calculate([{'course_id': 3}, {'c': 0}, {'c': 0}])
        self.assertEqual(value, 0)

    def test_half_completed(self):
        value, conn = self.calculate([{'course_id': 3}, {'c': 10}, {'c': 5}])
        self.assertEqual(value, 50.0)
        self.assertEqual(conn.execute.call_count, 3)

    def test_all_completed(self):
        value, _ = self.calculate([{'course_id': 3}, {'c': 10}, {'c': 10}])
        self.assertEqual(value, 100.0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
