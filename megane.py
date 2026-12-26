import sys


def read_square():
    size = int(sys.stdin.readline())
    return [list(map(int, sys.stdin.readline().split())) for _ in range(size)]


def megane(grid, pattern):
    size = len(pattern)
    starts = range(len(grid) - size + 1)
    for row in starts:
        for col in starts:
            if all(grid[row + offset][col:col + size] == expected
                   for offset, expected in enumerate(pattern)):
                return row, col
    return None


def main():
    grid = read_square()
    pattern = read_square()
    match = megane(grid, pattern)
    if match is not None:
        print("%d %d" % match)


if __name__ == "__main__":
    main()
