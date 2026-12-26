import subprocess
import sys
import unittest
from io import StringIO
from itertools import product
from pathlib import Path
from unittest.mock import patch

import megane


def encode(square):
    lines = [str(len(square))]
    lines.extend(" ".join(map(str, row)) for row in square)
    return "\n".join(lines) + "\n"


def binary_squares(size):
    for cells in product((0, 1), repeat=size * size):
        yield [cells[i:i + size] for i in range(0, len(cells), size)]


def reference(grid, pattern):
    size = len(pattern)
    for row, col in product(range(len(grid) - size + 1), repeat=2):
        if all(grid[row + i][col + j] == pattern[i][j]
               for i, j in product(range(size), repeat=2)):
            return "%d %d\n" % (row, col)
    return ""


class MeganeTests(unittest.TestCase):
    def check_cli(self, grid, pattern, expected):
        result = subprocess.run(
            [sys.executable, str(Path(__file__).with_name("megane.py"))],
            input=encode(grid) + encode(pattern),
            text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, expected)

    def test_overlapping_columns(self):
        grid = [[1, 1, 1],
                [0, 1, 1],
                [0, 0, 0]]
        self.check_cli(grid, [[1, 1], [1, 1]], "0 1\n")

    def test_overlapping_rows_after_two_matching_rows(self):
        grid = [[1, 1, 1, 0],
                [1, 1, 1, 0],
                [1, 1, 1, 0],
                [2, 2, 2, 0]]
        pattern = [[1, 1, 1], [1, 1, 1], [2, 2, 2]]
        self.check_cli(grid, pattern, "1 0\n")

    def test_first_in_row_major_order(self):
        grid = [[0, 1, 1, 1],
                [1, 1, 1, 1],
                [1, 1, 1, 1],
                [0, 0, 0, 0]]
        self.check_cli(grid, [[1, 1], [1, 1]], "0 1\n")

    def test_no_match(self):
        self.check_cli([[1, 1], [1, 0]], [[1, 1], [1, 1]], "")

    def test_larger_pattern(self):
        self.check_cli([[1]], [[1, 1], [1, 1]], "")

    def test_exhaustive_binary_squares(self):
        for n, m in product(range(1, 4), range(1, 3)):
            for grid, pattern in product(binary_squares(n), binary_squares(m)):
                data = encode(grid) + encode(pattern)
                output = StringIO()
                with patch.multiple(sys, stdin=StringIO(data), stdout=output):
                    megane.main()
                self.assertEqual(output.getvalue(), reference(grid, pattern), data)


if __name__ == "__main__":
    unittest.main()
