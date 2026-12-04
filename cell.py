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
