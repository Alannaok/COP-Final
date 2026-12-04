import sys
import pygame
#from board import Board -- remove after board is pushed   

CREAM = (253, 244, 231)
INK   = (43, 38, 36)
CORAL = (244, 105, 79)

WIDTH, HEIGHT = 540, 640
DIFFICULTY = {"EASY": 30, "MEDIUM": 40, "HARD": 50}

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Sudoku")


def load_font(size):
    return pygame.font.Font(None, size)


title_font = load_font(80)
btn_font = load_font(30)
small_font = load_font(24)


def quit_game():
    pygame.quit()
    sys.exit()


def draw_button(text, rect):
    hovered = rect.collidepoint(pygame.mouse.get_pos())
    if hovered:
        pygame.draw.rect(screen, CREAM, rect, border_radius=14)
        pygame.draw.rect(screen, CORAL, rect, width=3, border_radius=14)
        color = CORAL
    else:
        pygame.draw.rect(screen, CORAL, rect, border_radius=14)
        color = CREAM
    label = btn_font.render(text, True, color)
    screen.blit(label, label.get_rect(center=rect.center))


def start_screen():
    buttons = {name: pygame.Rect(170, 290 + i * 80, 200, 56)
               for i, name in enumerate(DIFFICULTY)}

    while True:
        screen.fill(CREAM)
        title = title_font.render("Sudoku", True, CORAL)
        screen.blit(title, title.get_rect(center=(WIDTH // 2, 150)))
        sub = small_font.render("pick a difficulty", True, INK)
        screen.blit(sub, sub.get_rect(center=(WIDTH // 2, 235)))
        for name, rect in buttons.items():
            draw_button(name, rect)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                quit_game()
            if event.type == pygame.MOUSEBUTTONDOWN:
                for name, rect in buttons.items():
                    if rect.collidepoint(event.pos):
                        return DIFFICULTY[name]
        pygame.display.update()


def end_screen(won):
    button = pygame.Rect(170, 380, 200, 56)
    while True:
        screen.fill(CREAM)
        msg = "You won!" if won else "Game over"
        text = title_font.render(msg, True, CORAL if won else INK)
        screen.blit(text, text.get_rect(center=(WIDTH // 2, 250)))
        draw_button("EXIT" if won else "RESTART", button)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                quit_game()
            if event.type == pygame.MOUSEBUTTONDOWN and button.collidepoint(event.pos):
                if won:
                    quit_game()
                return
        pygame.display.update()


def game_screen(removed):
    board = Board(WIDTH, WIDTH, screen, removed)
    reset_btn   = pygame.Rect(40, 575, 130, 44)
    restart_btn = pygame.Rect(205, 575, 130, 44)
    exit_btn    = pygame.Rect(370, 575, 130, 44)
    sel_row, sel_col = None, None
    pending = None

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                quit_game()

            if event.type == pygame.MOUSEBUTTONDOWN:
                if reset_btn.collidepoint(event.pos):
                    board.reset_to_original()
                    pending = None
                elif restart_btn.collidepoint(event.pos):
                    return None
                elif exit_btn.collidepoint(event.pos):
                    quit_game()
                else:
                    pos = board.click(*event.pos)
                    if pos:
                        sel_row, sel_col = pos
                        board.select(sel_row, sel_col)
                        pending = None

            if event.type == pygame.KEYDOWN and sel_row is not None:
                moved = False
                if event.key == pygame.K_UP:
                    sel_row, moved = max(0, sel_row - 1), True
                elif event.key == pygame.K_DOWN:
                    sel_row, moved = min(8, sel_row + 1), True
                elif event.key == pygame.K_LEFT:
                    sel_col, moved = max(0, sel_col - 1), True
                elif event.key == pygame.K_RIGHT:
                    sel_col, moved = min(8, sel_col + 1), True
                if moved:
                    board.select(sel_row, sel_col)
                    pending = None

                elif pygame.K_1 <= event.key <= pygame.K_9:
                    pending = event.key - pygame.K_0
                    board.sketch(pending)

                elif event.key == pygame.K_BACKSPACE:
                    board.clear()
                    pending = None

                elif event.key == pygame.K_RETURN and pending is not None:
                    board.place_number(pending)
                    pending = None
                    if board.is_full():
                        board.update_board()
                        return board.check_board()

        screen.fill(CREAM)
        board.draw()
        draw_button("RESET", reset_btn)
        draw_button("RESTART", restart_btn)
        draw_button("EXIT", exit_btn)
        pygame.display.update()


def main():
    while True:
        removed = start_screen()
        result = game_screen(removed)
        if result is not None:
            end_screen(result)


if __name__ == "__main__":
    main()