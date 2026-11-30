import os
import pygame
from object import Punkt


class Maze:
    def __init__(self, file_path: str):
        self.file_path = str(file_path)
        self.grid = []
        self.start_pos = None
        self.goal_pos = None

        self.load_maze()

    def load_maze(self):
        """Wczytuje plik tekstowy, waliduje dane i ustala pozycje S oraz G."""
        if not os.path.exists(self.file_path):
            raise FileNotFoundError(f"Nie znaleziono pliku mapy pod ścieżką: {self.file_path}")

        with open(self.file_path, "r", encoding="utf-8") as file:
            lines = [line.strip().replace(" ", "") for line in file if line.strip()]

        if not lines:
            raise ValueError("Błąd walidacji: Plik labiryntu jest pusty.")

        # 1. Walidacja prostokątności planszy
        width = len(lines[0])
        if not all(len(line) == width for line in lines):
            raise ValueError("Błąd walidacji: Plansza labiryntu nie jest prostokątna.")

        # 2. Walidacja dozwolonych znaków i zliczanie S oraz G
        allowed_chars = {"0", "1", "S", "G"}
        start_count = 0
        goal_count = 0

        self.grid = []
        for r, line in enumerate(lines):
            row = list(line)
            for c, char in enumerate(row):
                if char not in allowed_chars:
                    raise ValueError(f"Błąd walidacji: Niedozwolony znak '{char}' na pozycji ({r}, {c}).")
                if char == "S":
                    start_count += 1
                    self.start_pos = Punkt(c, r)  # x=kolumna, y=wiersz
                elif char == "G":
                    goal_count += 1
                    self.goal_pos = Punkt(c, r)
            self.grid.append(row)

        # 3. Sprawdzenie jednoznaczności S i G
        if start_count != 1:
            raise ValueError(f"Błąd walidacji: Oczekiwano 1 punktu S, znaleziono: {start_count}.")
        if goal_count != 1:
            raise ValueError(f"Błąd walidacji: Oczekiwano 1 punktu G, znaleziono: {goal_count}.")

    def display_maze(self, path=None, show_steps: bool = False):
        """Wyświetla labirynt w konsoli."""
        RESET = "\033[0m"
        SCIANA = f"\033[32m██ {RESET}"
        PUSTE = f"\033[90m·  {RESET}"
        START = f"\033[1;94m S {RESET}"
        META = f"\033[1;91m G {RESET}"
        TRASA = f"\033[1;93m ● {RESET}"

        path_list = list(path) if path else []
        step_map = {}
        for idx, p in enumerate(path_list):
            if p != self.start_pos and p != self.goal_pos:
                step_map[p] = idx

        for y, row in enumerate(self.grid):
            line_parts = []
            for x, cell in enumerate(row):
                p = Punkt(x, y)

                if p == self.start_pos:
                    line_parts.append(START)
                elif p == self.goal_pos:
                    line_parts.append(META)
                elif cell == "1":
                    line_parts.append(SCIANA)
                elif p in step_map:
                    if show_steps:
                        step_num = step_map[p]
                        label = f"{step_num:>2}" if step_num < 100 else "**"
                        line_parts.append(f"\033[1;93m{label} {RESET}")
                    else:
                        line_parts.append(TRASA)
                else:
                    line_parts.append(PUSTE)

            print("".join(line_parts))

        if path_list:
            print(
                f"Legenda: {START}Start  {META}Cel  {TRASA}Trasa  "
                f"{SCIANA}Ściana  {PUSTE}Wolne pole"
            )

    def display_maze_gui(
        self,
        path=None,
        visited=None,
        cell_size: int = 8,
        title: str = "Wizualizacja labiryntu",
    ):
        """
        Wyświetla labirynt w osobnym oknie za pomocą pygame.
        - path: lista punktów Punkt(x, y) tworząca ścieżkę
        - visited: opcjonalny zbiór/lista odwiedzonych punktów Punkt(x, y)
        - cell_size: rozmiar pojedynczego pola w pikselach
        """
        pygame.init()

        font = None
        legend_font = None
        try:
            pygame.font.init()
            font = pygame.font.SysFont("arial", max(10, cell_size - 2), bold=True)
            legend_font = pygame.font.SysFont("arial", 15)
        except Exception:
            font = None
            legend_font = None

        height = len(self.grid)
        width = len(self.grid[0]) if height > 0 else 0
        legend_height = 44

        screen = pygame.display.set_mode(
            (max(360, width * cell_size), height * cell_size + legend_height)
        )
        pygame.display.set_caption(title)

        # Kolory (R, G, B)
        BG_LEGEND = (28, 30, 36)
        TEXT_COLOR = (235, 235, 240)
        WALL = (46, 125, 50)
        EMPTY = (245, 245, 247)
        GRID_LINE = (210, 214, 220)
        VISITED = (187, 222, 251)
        PATH = (255, 193, 7)
        START = (33, 150, 243)
        GOAL = (244, 67, 54)

        path_set = set(path) if path else set()
        visited_set = set(visited) if visited else set()
        visited_only = visited_set - path_set

        clock = pygame.time.Clock()
        running = True

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN and event.key in (
                    pygame.K_ESCAPE,
                    pygame.K_RETURN,
                    pygame.K_SPACE,
                ):
                    running = False

            screen.fill(BG_LEGEND)

            for y, row in enumerate(self.grid):
                for x, cell in enumerate(row):
                    p = Punkt(x, y)
                    rect = pygame.Rect(x * cell_size, y * cell_size, cell_size, cell_size)

                    if cell == "1":
                        color = WALL
                    elif p in path_set:
                        color = PATH
                    elif p in visited_only:
                        color = VISITED
                    else:
                        color = EMPTY

                    pygame.draw.rect(screen, color, rect)
                    if cell_size >= 6:
                        pygame.draw.rect(screen, GRID_LINE, rect, 1)

                    if p == self.start_pos:
                        pygame.draw.rect(screen, START, rect)
                        if font:
                            label = font.render("S", True, (255, 255, 255))
                            screen.blit(label, label.get_rect(center=rect.center))
                    elif p == self.goal_pos:
                        pygame.draw.rect(screen, GOAL, rect)
                        if font:
                            label = font.render("G", True, (255, 255, 255))
                            screen.blit(label, label.get_rect(center=rect.center))

            # Pasek legendy na dole okna
            legend_y = height * cell_size + 12
            items = [
                (START, "Start"),
                (GOAL, "Cel"),
                (PATH, "Ścieżka"),
                (VISITED, "Odwiedzone"),
                (WALL, "Ściana"),
            ]
            cursor_x = 12
            for col, text in items:
                pygame.draw.rect(screen, col, pygame.Rect(cursor_x, legend_y, 18, 18))
                if legend_font:
                    txt_surf = legend_font.render(text, True, TEXT_COLOR)
                    screen.blit(txt_surf, (cursor_x + 24, legend_y + 1))
                    cursor_x += 24 + txt_surf.get_width() + 18
                else:
                    cursor_x += 32

            pygame.display.flip()
            clock.tick(60)

        pygame.quit()
    def display_views_gui(self, views: list[dict], cell_size: int = 8):
        """
        Wyświetla wiele widoków (np. Start, BFS, DFS, A*) w jednym oknie z panelem wyników.
        Sterowanie: strzałki Lewo/Prawo lub klawisze 1..9 przełączają widok, ESC zamyka.
        """
        if not views:
            return

        pygame.init()

        title_font = None
        body_font = None
        cell_font = None
        try:
            pygame.font.init()
            title_font = pygame.font.SysFont("arial", 20, bold=True)
            body_font = pygame.font.SysFont("arial", 16)
            cell_font = pygame.font.SysFont("arial", max(10, cell_size - 2), bold=True)
        except Exception:
            title_font = None
            body_font = None
            cell_font = None

        height = len(self.grid)
        width = len(self.grid[0]) if height > 0 else 0
        map_w = width * cell_size
        map_h = height * cell_size
        panel_w = 290
        win_w = map_w + panel_w
        win_h = max(map_h, 340)

        screen = pygame.display.set_mode((win_w, win_h))
        pygame.display.set_caption("Przeglądarka algorytmów — Labirynt")

        # Kolory
        BG_PANEL = (28, 30, 36)
        CARD_BG = (40, 44, 52)
        TEXT_MAIN = (240, 242, 245)
        TEXT_MUTED = (165, 172, 185)
        ACCENT = (255, 193, 7)
        WALL = (46, 125, 50)
        EMPTY = (245, 245, 247)
        GRID_LINE = (210, 214, 220)
        VISITED = (187, 222, 251)
        PATH = (255, 193, 7)
        START = (33, 150, 243)
        GOAL = (244, 67, 54)

        def draw_text(surf, font, text, color, pos):
            if font and text:
                rendered = font.render(text, True, color)
                surf.blit(rendered, pos)
                return rendered.get_height()
            return 0

        idx = 0
        clock = pygame.time.Clock()
        running = True

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        idx = (idx + 1) % len(views)
                    elif event.key in (pygame.K_LEFT, pygame.K_a):
                        idx = (idx - 1) % len(views)
                    elif pygame.K_1 <= event.key <= pygame.K_9:
                        num_idx = event.key - pygame.K_1
                        if num_idx < len(views):
                            idx = num_idx

            current = views[idx]
            path_set = set(current["path"]) if current.get("path") else set()
            visited_set = set(current["visited"]) if current.get("visited") else set()
            visited_only = visited_set - path_set

            screen.fill(BG_PANEL)

            # 1. Rysowanie labiryntu po lewej
            for y, row in enumerate(self.grid):
                for x, cell in enumerate(row):
                    p = Punkt(x, y)
                    rect = pygame.Rect(x * cell_size, y * cell_size, cell_size, cell_size)

                    if cell == "1":
                        color = WALL
                    elif p in path_set:
                        color = PATH
                    elif p in visited_only:
                        color = VISITED
                    else:
                        color = EMPTY

                    pygame.draw.rect(screen, color, rect)
                    if cell_size >= 6:
                        pygame.draw.rect(screen, GRID_LINE, rect, 1)

                    if p == self.start_pos:
                        pygame.draw.rect(screen, START, rect)
                        if cell_font:
                            lbl = cell_font.render("S", True, (255, 255, 255))
                            screen.blit(lbl, lbl.get_rect(center=rect.center))
                    elif p == self.goal_pos:
                        pygame.draw.rect(screen, GOAL, rect)
                        if cell_font:
                            lbl = cell_font.render("G", True, (255, 255, 255))
                            screen.blit(lbl, lbl.get_rect(center=rect.center))

            # 2. Panel boczny z wynikami po prawej
            px = map_w + 16
            py = 16

            draw_text(screen, title_font, f"Widok {idx + 1}/{len(views)}", ACCENT, (px, py))
            py += 28
            draw_text(screen, title_font, current.get("title", ""), TEXT_MAIN, (px, py))
            py += 36

            card_rect = pygame.Rect(px, py, panel_w - 32, 130)
            pygame.draw.rect(screen, CARD_BG, card_rect, border_radius=8)

            cost = current.get("cost")
            visited_count = current.get("visited_count")
            time_ms = current.get("time_ms")

            cost_str = f"{cost} kroków" if cost is not None else ("Brak ścieżki" if idx > 0 else "-")
            visited_str = str(visited_count) if visited_count is not None else "-"
            time_str = f"{time_ms:.2f} ms" if time_ms is not None else "-"

            cy = py + 14
            for line in [
                f"Koszt ścieżki: {cost_str}",
                f"Odwiedzone stany: {visited_str}",
                f"Czas wykonania: {time_str}",
            ]:
                h = draw_text(screen, body_font, line, TEXT_MAIN, (px + 12, cy))
                cy += max(26, h + 8)

            py += 148

            # Legenda
            draw_text(screen, body_font, "Legenda:", TEXT_MUTED, (px, py))
            py += 24
            legend_items = [
                (START, "Start (S)"),
                (GOAL, "Cel (G)"),
                (PATH, "Ścieżka"),
                (VISITED, "Odwiedzone"),
                (WALL, "Ściana"),
            ]
            for col, label_txt in legend_items:
                pygame.draw.rect(screen, col, pygame.Rect(px, py + 2, 16, 16))
                draw_text(screen, body_font, label_txt, TEXT_MAIN, (px + 24, py))
                py += 24

            py += 12
            draw_text(screen, body_font, "← / → : zmiana widoku", TEXT_MUTED, (px, py))
            py += 22
            draw_text(screen, body_font, "1-9 : wybór widoku | ESC : wyjście", TEXT_MUTED, (px, py))

            pygame.display.flip()
            clock.tick(60)

        pygame.quit()