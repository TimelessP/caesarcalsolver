#!/usr/bin/env python3
"""
Caesar Calendar Solver - A puzzle solver for the Caesar Calendar block puzzle.

The puzzle requires placing 10 pieces on a board such that only three cells
remain uncovered: the current month, day of month, and day of week.
"""

import argparse
import copy
from typing import List, Tuple, Optional

# Board layout - None represents empty/invalid cells
MONTHS = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']
WEEKDAYS = ['SUN', 'MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT']

# Board structure (7 columns x 8 rows)
# Row 0: JAN FEB MAR APR MAY JUN
# Row 1: JUL AUG SEP OCT NOV DEC
# Row 2: 1   2   3   4   5   6   7
# Row 3: 8   9   10  11  12  13  14
# Row 4: 15  16  17  18  19  20  21
# Row 5: 22  23  24  25  26  27  28
# Row 6: 29  30  31  SUN MON TUE WED
# Row 7: -   -   -   -   THU FRI SAT

def create_board() -> List[List[Optional[str]]]:
    """Create the Caesar Calendar board layout."""
    board = []
    # Row 0: Months Jan-Jun (6 cells, position 6 is invalid)
    board.append(['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', None])
    # Row 1: Months Jul-Dec (6 cells, position 6 is invalid)
    board.append(['JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC', None])
    # Row 2: Days 1-7
    board.append(['1', '2', '3', '4', '5', '6', '7'])
    # Row 3: Days 8-14
    board.append(['8', '9', '10', '11', '12', '13', '14'])
    # Row 4: Days 15-21
    board.append(['15', '16', '17', '18', '19', '20', '21'])
    # Row 5: Days 22-28
    board.append(['22', '23', '24', '25', '26', '27', '28'])
    # Row 6: Days 29-31, Weekdays Sun-Wed
    board.append(['29', '30', '31', 'SUN', 'MON', 'TUE', 'WED'])
    # Row 7: Invalid cells, then Thu-Sat (aligned with Wed above)
    board.append([None, None, None, None, 'THU', 'FRI', 'SAT'])
    return board


# Piece definitions (1 = solid, 0 = hole)
# Each piece is a 2D list aligned top-left with explicit zeros
PIECES = [
    # Piece 0 (A) - L-shape variant
    [[1, 1, 0],
     [0, 1, 0],
     [0, 1, 1]],
    # Piece 1 (B) - U-shape
    [[1, 1, 1],
     [1, 0, 1]],
    # Piece 2 (C) - I-shape, 4 long
    [[1, 1, 1, 1]],
    # Piece 3 (D) - P-shape
    [[1, 1, 1],
     [1, 1, 0]],
    # Piece 4 (E) - L-shape tall (stem on right)
    [[1, 1, 1],
     [0, 0, 1],
     [0, 0, 1]],
    # Piece 5 (F) - L-shape extended
    [[1, 1, 1, 0],
     [0, 0, 1, 1]],
    # Piece 6 (G) - S-shape
    [[1, 1, 0],
     [0, 1, 1]],
    # Piece 7 (H) - J-shape long
    [[1, 1, 1, 1],
     [0, 0, 0, 1]],
    # Piece 8 (I) - L-shape small
    [[1, 1, 1],
     [0, 0, 1]],
    # Piece 9 (J) - T-shape variant (stem in middle)
    [[1, 1, 1],
     [0, 1, 0],
     [0, 1, 0]],
]

# Labels for pieces (A-J)
PIECE_LABELS = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J']

# ANSI color codes for terminal output
COLORS = [
    '\033[41m',  # Red - A
    '\033[42m',  # Green - B
    '\033[43m',  # Yellow - C
    '\033[44m',  # Blue - D
    '\033[45m',  # Purple - E
    '\033[46m',  # Cyan - F
    '\033[100m',  # Gray - G
    '\033[104m',  # Light Blue - H
    '\033[105m',  # Light Magenta - I
    '\033[107m',  # Bright White - J
]
RESET = '\033[0m'
BOLD = '\033[1m'


def normalize_piece(piece: List[List[int]]) -> List[List[int]]:
    """Normalize a piece to have consistent row lengths."""
    if not piece:
        return piece
    max_width = max(len(row) for row in piece)
    normalized = []
    for row in piece:
        normalized.append(row + [0] * (max_width - len(row)))
    return normalized


def rotate_90(piece: List[List[int]]) -> List[List[int]]:
    """Rotate a piece 90 degrees clockwise."""
    piece = normalize_piece(piece)
    if not piece:
        return piece
    rows = len(piece)
    cols = len(piece[0])
    rotated = [[piece[rows - 1 - r][c] for r in range(rows)] for c in range(cols)]
    return rotated


def flip_horizontal(piece: List[List[int]]) -> List[List[int]]:
    """Flip a piece horizontally."""
    return [row[::-1] for row in piece]


def get_all_orientations(piece: List[List[int]]) -> List[List[List[int]]]:
    """Get all unique orientations of a piece (rotations and flips)."""
    orientations = []
    seen = set()
    
    current = piece
    for _ in range(4):  # 4 rotations
        normalized = normalize_piece(current)
        # Convert to tuple for hashing
        key = tuple(tuple(row) for row in normalized)
        if key not in seen:
            seen.add(key)
            orientations.append(normalized)
        current = rotate_90(current)
    
    # Flip and rotate
    flipped = flip_horizontal(piece)
    current = flipped
    for _ in range(4):  # 4 rotations of flipped
        normalized = normalize_piece(current)
        key = tuple(tuple(row) for row in normalized)
        if key not in seen:
            seen.add(key)
            orientations.append(normalized)
        current = rotate_90(current)
    
    return orientations


def get_piece_cells(piece: List[List[int]], row: int, col: int) -> List[Tuple[int, int]]:
    """Get the board coordinates that a piece would occupy at given position."""
    cells = []
    for r, piece_row in enumerate(piece):
        for c, val in enumerate(piece_row):
            if val == 1:
                cells.append((row + r, col + c))
    return cells


def can_place_piece(board_state: List[List[str]], piece: List[List[int]], 
                    row: int, col: int, target_cells: set) -> bool:
    """Check if a piece can be placed at the given position."""
    cells = get_piece_cells(piece, row, col)
    
    for r, c in cells:
        # Check bounds
        if r < 0 or r >= len(board_state) or c < 0 or c >= len(board_state[0]):
            return False
        # Check if cell is invalid (None in original board) or already occupied
        if board_state[r][c] is None:
            return False
        if board_state[r][c] != '.':  # Already occupied by another piece
            return False
        # Check if trying to cover a target date cell
        if (r, c) in target_cells:
            return False
    
    return True


def place_piece(board_state: List[List[str]], piece: List[List[int]], 
                row: int, col: int, label: str) -> List[List[str]]:
    """Place a piece on the board and return new board state."""
    new_board = [row[:] for row in board_state]
    cells = get_piece_cells(piece, row, col)
    for r, c in cells:
        new_board[r][c] = label
    return new_board


def find_target_cells(board: List[List[Optional[str]]], month: int, day: int, weekday: int) -> set:
    """Find the cells that should remain uncovered (the target date)."""
    target_cells = set()
    
    # Month (1-12)
    month_name = MONTHS[month - 1]
    for r, row in enumerate(board):
        for c, cell in enumerate(row):
            if cell == month_name:
                target_cells.add((r, c))
                break
    
    # Day of month (1-31)
    day_str = str(day)
    for r, row in enumerate(board):
        for c, cell in enumerate(row):
            if cell == day_str:
                target_cells.add((r, c))
                break
    
    # Day of week (1-7, Sunday=1)
    weekday_name = WEEKDAYS[weekday - 1]
    for r, row in enumerate(board):
        for c, cell in enumerate(row):
            if cell == weekday_name:
                target_cells.add((r, c))
                break
    
    return target_cells


def init_board_state(board: List[List[Optional[str]]], target_cells: set) -> List[List[str]]:
    """Initialize board state for solving - '.' for empty valid cells."""
    state = []
    for r, row in enumerate(board):
        state_row = []
        for c, cell in enumerate(row):
            if cell is None:
                state_row.append(None)
            elif (r, c) in target_cells:
                state_row.append('*')  # Target cell - must remain uncovered
            else:
                state_row.append('.')  # Empty cell to be covered
        state.append(state_row)
    return state


def is_solved(board_state: List[List[str]]) -> bool:
    """Check if the puzzle is solved (no '.' cells remaining)."""
    for row in board_state:
        for cell in row:
            if cell == '.':
                return False
    return True


def solve(board_state: List[List[str]], pieces_remaining: List[int], 
          all_orientations: List[List[List[List[int]]]], target_cells: set,
          placements: List[Tuple[int, List[List[int]], int, int]]) -> Optional[List[Tuple[int, List[List[int]], int, int]]]:
    """
    Recursive solver using backtracking.
    Returns list of (piece_index, orientation, row, col) for solution.
    """
    if not pieces_remaining:
        if is_solved(board_state):
            return placements
        return None
    
    # Find first empty cell to try to fill
    first_empty = None
    for r, row in enumerate(board_state):
        for c, cell in enumerate(row):
            if cell == '.':
                first_empty = (r, c)
                break
        if first_empty:
            break
    
    if not first_empty:
        return placements if is_solved(board_state) else None
    
    # Try each remaining piece
    for i, piece_idx in enumerate(pieces_remaining):
        orientations = all_orientations[piece_idx]
        
        # Try each orientation
        for orientation in orientations:
            # Try positions that could cover the first empty cell
            piece_height = len(orientation)
            piece_width = len(orientation[0]) if orientation else 0
            
            # Calculate possible start positions
            for dr in range(piece_height):
                for dc in range(piece_width):
                    # Check if this position in the piece is solid
                    if dr < len(orientation) and dc < len(orientation[dr]) and orientation[dr][dc] == 1:
                        start_row = first_empty[0] - dr
                        start_col = first_empty[1] - dc
                        
                        if can_place_piece(board_state, orientation, start_row, start_col, target_cells):
                            # Place the piece
                            new_board = place_piece(board_state, orientation, start_row, start_col, 
                                                   PIECE_LABELS[piece_idx])
                            new_remaining = pieces_remaining[:i] + pieces_remaining[i+1:]
                            new_placements = placements + [(piece_idx, orientation, start_row, start_col)]
                            
                            # Recurse
                            result = solve(new_board, new_remaining, all_orientations, 
                                         target_cells, new_placements)
                            if result is not None:
                                return result
    
    return None


def print_board(board_state: List[List[str]], use_colors: bool = True):
    """Print the board state with colors."""
    print()
    for row in board_state:
        line = ""
        for cell in row:
            if cell is None:
                line += "   "
            elif cell == '*':
                if use_colors:
                    line += f"{BOLD}[ ]{RESET}"
                else:
                    line += "[ ]"
            elif cell == '.':
                line += " . "
            elif cell in PIECE_LABELS:
                idx = PIECE_LABELS.index(cell)
                if use_colors:
                    line += f"{COLORS[idx]}{BOLD} {cell} {RESET}"
                else:
                    line += f" {cell} "
            else:
                line += f" {cell} "
        print(line)
    print()


def print_solution_steps(board: List[List[Optional[str]]], target_cells: set,
                         solution: List[Tuple[int, List[List[int]], int, int]], 
                         use_colors: bool = True):
    """Print step-by-step placement of pieces."""
    print("\n" + "=" * 50)
    print("SOLUTION - Step by Step Piece Placement")
    print("=" * 50)
    
    board_state = init_board_state(board, target_cells)
    
    for step, (piece_idx, orientation, row, col) in enumerate(solution, 1):
        label = PIECE_LABELS[piece_idx]
        color = COLORS[piece_idx] if use_colors else ""
        reset = RESET if use_colors else ""
        
        print(f"\nStep {step}: Place piece {color}{BOLD}{label}{reset} at row {row}, col {col}")
        print(f"Piece shape:")
        for piece_row in orientation:
            shape_line = "  "
            for val in piece_row:
                if val == 1:
                    shape_line += f"{color}{BOLD}#{reset} " if use_colors else "# "
                else:
                    shape_line += ". "
            print(shape_line)
        
        board_state = place_piece(board_state, orientation, row, col, label)
        print("\nBoard after placement:")
        print_board(board_state, use_colors)


def print_final_solution(board: List[List[Optional[str]]], target_cells: set,
                         solution: List[Tuple[int, List[List[int]], int, int]],
                         month: int, day: int, weekday: int, use_colors: bool = True):
    """Print the final solved board."""
    board_state = init_board_state(board, target_cells)
    
    for piece_idx, orientation, row, col in solution:
        board_state = place_piece(board_state, orientation, row, col, PIECE_LABELS[piece_idx])
    
    print("\n" + "=" * 50)
    print(f"FINAL SOLUTION for {MONTHS[month-1]} {day}, {WEEKDAYS[weekday-1]}")
    print("=" * 50)
    print("\nLegend: [ ] = Target date cells (uncovered)")
    print("        A-J = Piece labels")
    print_board(board_state, use_colors)
    
    # Print piece legend
    print("Piece Legend:")
    for i, label in enumerate(PIECE_LABELS):
        color = COLORS[i] if use_colors else ""
        reset = RESET if use_colors else ""
        print(f"  {color}{BOLD}{label}{reset}: Piece {i+1}")


def validate_date(month: int, day: int, weekday: int) -> bool:
    """Validate the input date parameters."""
    if month < 1 or month > 12:
        print(f"Error: Month must be between 1 and 12 (got {month})")
        return False
    if day < 1 or day > 31:
        print(f"Error: Day must be between 1 and 31 (got {day})")
        return False
    if weekday < 1 or weekday > 7:
        print(f"Error: Weekday must be between 1 (Sunday) and 7 (Saturday) (got {weekday})")
        return False
    
    # Check valid days for month
    days_in_month = [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if day > days_in_month[month - 1]:
        print(f"Error: {MONTHS[month-1]} only has {days_in_month[month-1]} days")
        return False
    
    return True


def main():
    parser = argparse.ArgumentParser(
        description='Caesar Calendar Puzzle Solver',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  %(prog)s --month 1 --day 1 --weekday 1    # January 1st, Sunday
  %(prog)s -m 12 -d 25 -w 4                 # December 25th, Wednesday
  %(prog)s --month 7 --day 4 --weekday 5    # July 4th, Thursday

Weekday numbers:
  1=Sunday, 2=Monday, 3=Tuesday, 4=Wednesday, 5=Thursday, 6=Friday, 7=Saturday
        '''
    )
    parser.add_argument('-m', '--month', type=int, required=True,
                        help='Month number (1-12, where 1=January)')
    parser.add_argument('-d', '--day', type=int, required=True,
                        help='Day of month (1-31)')
    parser.add_argument('-w', '--weekday', type=int, required=True,
                        help='Day of week (1-7, where 1=Sunday)')
    parser.add_argument('--no-color', action='store_true',
                        help='Disable colored output')
    parser.add_argument('--steps', action='store_true',
                        help='Show step-by-step solution')
    
    args = parser.parse_args()
    
    if not validate_date(args.month, args.day, args.weekday):
        return 1
    
    use_colors = not args.no_color
    
    print(f"\nSolving Caesar Calendar for: {MONTHS[args.month-1]} {args.day}, {WEEKDAYS[args.weekday-1]}")
    print("Please wait...")
    
    # Create board and find target cells
    board = create_board()
    target_cells = find_target_cells(board, args.month, args.day, args.weekday)
    
    # Pre-compute all orientations for each piece
    all_orientations = [get_all_orientations(piece) for piece in PIECES]
    
    # Initialize board state
    board_state = init_board_state(board, target_cells)
    
    # Solve
    pieces_remaining = list(range(len(PIECES)))
    solution = solve(board_state, pieces_remaining, all_orientations, target_cells, [])
    
    if solution:
        if args.steps:
            print_solution_steps(board, target_cells, solution, use_colors)
        print_final_solution(board, target_cells, solution, args.month, args.day, args.weekday, use_colors)
        print("\nPuzzle solved successfully!")
        return 0
    else:
        print("\nNo solution found! This shouldn't happen for valid dates.")
        return 1


if __name__ == '__main__':
    exit(main())
