# Caesar Calendar Solver

A Python CLI tool that solves the Caesar Calendar block puzzle for any given date.

![Screenshot](screenshot.png)

## About the Puzzle

The Caesar Calendar is a physical block puzzle where you place 10 uniquely shaped pieces on a board, leaving exactly three cells uncovered to display:
- The current **month** (JAN-DEC)
- The **day of the month** (1-31)
- The **day of the week** (SUN-SAT)

## Board Layout

```
JAN FEB MAR APR MAY JUN
JUL AUG SEP OCT NOV DEC
 1   2   3   4   5   6   7
 8   9  10  11  12  13  14
15  16  17  18  19  20  21
22  23  24  25  26  27  28
29  30  31  SUN MON TUE WED
                THU FRI SAT
```

## Installation

No dependencies required - uses only Python standard library.

```bash
git clone https://github.com/TimelessP/caesarcalsolver.git
cd caesarcalsolver
chmod +x caesarcalsolver.py
```

## Usage

```bash
python3 caesarcalsolver.py --month <1-12> --day <1-31> --weekday <1-7>
```

### Parameters

| Parameter | Short | Description |
|-----------|-------|-------------|
| `--month` | `-m` | Month number (1=January, 12=December) |
| `--day` | `-d` | Day of month (1-31) |
| `--weekday` | `-w` | Day of week (1=Sunday, 7=Saturday) |
| `--no-color` | | Disable colored output |
| `--steps` | | Show step-by-step piece placement |

### Examples

```bash
# January 5th, Monday
python3 caesarcalsolver.py -m 1 -d 5 -w 2

# December 25th, Wednesday
python3 caesarcalsolver.py --month 12 --day 25 --weekday 4

# July 4th, Thursday (with step-by-step output)
python3 caesarcalsolver.py -m 7 -d 4 -w 5 --steps
```

### Weekday Reference

| Number | Day |
|--------|-----|
| 1 | Sunday |
| 2 | Monday |
| 3 | Tuesday |
| 4 | Wednesday |
| 5 | Thursday |
| 6 | Friday |
| 7 | Saturday |

## Output

The solver displays:
- A visual representation of the solved board
- Each piece labeled A-J with colors (in supported terminals)
- `[ ]` markers for the three uncovered date cells

## The 10 Pieces

```
A:        B:        C:          D:        E:
# # .     # # #     # # # #     # # #     # # #
. # .     # . #                 # # .     . . #
. # #                                     . . #

F:          G:        H:          I:        J:
# # # .     # # .     # # # #     # # #     # # #
. . # #     . # #     . . . #     . . #     . # .
                                            . # .
```

## Algorithm

The solver uses a recursive backtracking algorithm:
1. Find the first empty cell on the board
2. Try each remaining piece in all possible orientations (rotations + flips)
3. If a piece fits without covering target date cells, place it and recurse
4. If no piece fits, backtrack and try alternative placements
5. Continue until all pieces are placed

Every valid date combination has at least one solution.

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Author

Timeless Prototype (2026)
