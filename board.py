import pygame


class Cell:
    """One square on a Sudoku board. A value of 0 means empty."""

    def __init__(self, value, row, col, screen, *, cell_size=60, origin=(0, 0)):
        self.value = value
        self.row = row
        self.col = col
        self.screen = screen
        self.cell_size = cell_size
        self.origin = origin
        self.sketched_value = 0
        self.selected = False
        self.is_fixed = value != 0

    def set_cell_value(self, value):
        """Set or clear an editable cell and remove its pencil mark."""
        if not self.is_fixed:
            self.value = value
            self.sketched_value = 0

    def set_sketched_value(self, value):
        """Set or clear the pencil mark in an empty, editable cell."""
        if not self.is_fixed and self.value == 0:
            self.sketched_value = value

    def draw(self):
        """Draw the digit or pencil mark and outline the selected cell."""
        x = self.origin[0] + self.col * self.cell_size
        y = self.origin[1] + self.row * self.cell_size
        rect = pygame.Rect(x, y, self.cell_size, self.cell_size)

        if self.value != 0:
            font = pygame.font.Font(None, max(1, self.cell_size * 2 // 3))
            digit = font.render(str(self.value), True, (0, 0, 0))
            self.screen.blit(digit, digit.get_rect(center=rect.center))
        elif self.sketched_value != 0:
            font = pygame.font.Font(None, max(1, self.cell_size // 3))
            digit = font.render(str(self.sketched_value), True, (100, 100, 100))
            padding = max(2, self.cell_size // 10)
            self.screen.blit(digit, (x + padding, y + padding))

        if self.selected:
            pygame.draw.rect(self.screen, (255, 0, 0), rect.inflate(-4, -4), 3)


class Board:
    """Manage the cells, selection, and rules for a 9×9 Sudoku grid."""

    SIZE = 9
    BOX_SIZE = 3
    REMOVED_CELLS = {"easy": 30, "medium": 40, "hard": 50}
    DIGITS = frozenset(range(1, 10))

    def __init__(self, width, height, screen, difficulty, *, origin=(0, 0)):
        from sudoku_generator import generate_sudoku

        self.screen = screen
        self.origin = origin
        self.cell_size = min(width, height) // self.SIZE
        if self.cell_size < 1:
            raise ValueError("The board must be at least 9 pixels wide and tall.")

        empty_count = self.REMOVED_CELLS[difficulty.lower()]
        puzzle = generate_sudoku(self.SIZE, empty_count)
        self.cells = [
            [
                Cell(value, row, col, screen, cell_size=self.cell_size, origin=origin)
                for col, value in enumerate(values)
            ]
            for row, values in enumerate(puzzle)
        ]
        self.selected = None
        self.update_board()

    def draw(self):
        """Draw the board background, grid lines, and cells."""
        x, y = self.origin
        side = self.SIZE * self.cell_size
        pygame.draw.rect(self.screen, (255, 255, 255), (x, y, side, side))

        for index in range(self.SIZE + 1):
            offset = index * self.cell_size
            thickness = 3 if index % self.BOX_SIZE == 0 else 1
            pygame.draw.line(
                self.screen, (0, 0, 0), (x + offset, y), (x + offset, y + side), thickness
            )
            pygame.draw.line(
                self.screen, (0, 0, 0), (x, y + offset), (x + side, y + offset), thickness
            )

        for row in self.cells:
            for cell in row:
                cell.draw()

    def select(self, row, col):
        """Select an in-bounds cell, including an original clue."""
        if not (0 <= row < self.SIZE and 0 <= col < self.SIZE):
            return
        if self.selected is not None:
            old_row, old_col = self.selected
            self.cells[old_row][old_col].selected = False
        self.selected = (row, col)
        self.cells[row][col].selected = True

    def click(self, x, y):
        """Convert a mouse position to (row, col), or return None."""
        left, top = self.origin
        side = self.SIZE * self.cell_size
        if left <= x < left + side and top <= y < top + side:
            return (y - top) // self.cell_size, (x - left) // self.cell_size
        return None

    def clear(self):
        """Clear the selected cell if it is editable."""
        if self.selected is not None:
            row, col = self.selected
            self.cells[row][col].set_cell_value(0)
            self.update_board()

    def sketch(self, value):
        """Pencil a digit into the selected empty cell."""
        if self.selected is not None and value in self.DIGITS:
            row, col = self.selected
            self.cells[row][col].set_sketched_value(value)

    def place_number(self, value):
        """Submit a digit in the selected editable cell."""
        if self.selected is None or value not in self.DIGITS:
            return False
        row, col = self.selected
        cell = self.cells[row][col]
        if cell.is_fixed:
            return False
        cell.set_cell_value(value)
        self.update_board()
        return True

    def reset_to_original(self):
        """Clear all player entries, pencil marks, and the selection."""
        for row in self.cells:
            for cell in row:
                cell.set_cell_value(0)
                cell.selected = False
        self.selected = None
        self.update_board()

    def is_full(self):
        """Return whether every cell contains a confirmed digit."""
        return self.find_empty() is None

    def update_board(self):
        """Copy confirmed cell values into the numeric grid."""
        self.board = [[cell.value for cell in row] for row in self.cells]

    def find_empty(self):
        """Return the first empty cell as (row, col), or None."""
        for row_index, row in enumerate(self.cells):
            for col_index, cell in enumerate(row):
                if cell.value == 0:
                    return row_index, col_index
        return None

    def check_board(self):
        """Check that every row, column, and box contains 1 through 9."""
        self.update_board()
        for row, col in zip(self.board, zip(*self.board)):
            if set(row) != self.DIGITS or set(col) != self.DIGITS:
                return False

        for top in range(0, self.SIZE, self.BOX_SIZE):
            for left in range(0, self.SIZE, self.BOX_SIZE):
                box = {
                    self.board[row][col]
                    for row in range(top, top + self.BOX_SIZE)
                    for col in range(left, left + self.BOX_SIZE)
                }
                if box != self.DIGITS:
                    return False
        return True
