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
        Wyświetla wiele widoków w jednym oknie z panelem parametrów i odwiedzonymi stanami.
        Sterowanie: strzałki Lewo/Prawo (lub A/D) oraz klawisze 1..9 przełączają widok, ESC zamyka.
        """
        if not views:
            return

        pygame.init()

        title_font = None
        body_font = None
        small_font = None
        cell_font = None
        try:
            pygame.font.init()
            title_font = pygame.font.SysFont("arial", 19, bold=True)
            body_font = pygame.font.SysFont("arial", 15)
            small_font = pygame.font.SysFont("arial", 13)
            cell_font = pygame.font.SysFont("arial", max(10, cell_size - 2), bold=True)
        except Exception:
            title_font = None
            body_font = None
            small_font = None
            cell_font = None

        height = len(self.grid)
        width = len(self.grid[0]) if height > 0 else 0
        total_cells = max(1, height * width)
        map_w = width * cell_size
        map_h = height * cell_size
        panel_w = 340
        win_w = map_w + panel_w
        win_h = max(map_h, 460)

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

        def render_map_surface(view_data: dict) -> pygame.Surface:
            surf = pygame.Surface((map_w, map_h))
            path_set = set(view_data["path"]) if view_data.get("path") else set()
            visited_raw = view_data.get("visited")
            visited_set = set(visited_raw) if isinstance(visited_raw, (set, list, tuple)) else set()
            visited_only = visited_set - path_set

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

                    pygame.draw.rect(surf, color, rect)
                    if cell_size >= 6:
                        pygame.draw.rect(surf, GRID_LINE, rect, 1)

                    if p == self.start_pos:
                        pygame.draw.rect(surf, START, rect)
                        if cell_font:
                            lbl = cell_font.render("S", True, (255, 255, 255))
                            surf.blit(lbl, lbl.get_rect(center=rect.center))
                    elif p == self.goal_pos:
                        pygame.draw.rect(surf, GOAL, rect)
                        if cell_font:
                            lbl = cell_font.render("G", True, (255, 255, 255))
                            surf.blit(lbl, lbl.get_rect(center=rect.center))
            return surf

        def format_view_metrics(view_idx: int, view_data: dict) -> dict:
            path = view_data.get("path")
            cost = view_data.get("cost")
            if cost is None and path:
                cost = len(path) - 1

            visited_raw = view_data.get("visited")
            visited_count = view_data.get("visited_count")
            if visited_count is None and isinstance(visited_raw, (set, list, tuple)):
                visited_count = len(visited_raw)

            time_ms = view_data.get("time_ms")
            heuristic = view_data.get("heuristic", "-")
            alpha = view_data.get("alpha", "-")
            beta = view_data.get("beta", "-")

            cost_str = f"{cost} kroków" if cost is not None else ("Brak ścieżki" if view_idx > 0 else "-")
            visited_str = (
                f"{visited_count} ({visited_count * 100 / total_cells:.1f}%)"
                if visited_count is not None
                else "-"
            )
            time_str = f"{time_ms:.3f} ms" if time_ms is not None else "-"
            path_len_str = str(len(path)) if path else "-"

            return {
                "title": view_data.get("title", ""),
                "heuristic": str(heuristic) if heuristic is not None else "-",
                "alpha": str(alpha) if alpha is not None else "-",
                "beta": str(beta) if beta is not None else "-",
                "cost_str": cost_str,
                "path_len_str": path_len_str,
                "visited_str": visited_str,
                "time_str": time_str,
            }

        def print_view_to_console(view_idx: int, m: dict):
            print(
                f"[{view_idx + 1}/{len(views)}] {m['title']} | "
                f"h={m['heuristic']}, alpha={m['alpha']}, beta={m['beta']} | "
                f"Koszt={m['cost_str']} (węzłów={m['path_len_str']}) | "
                f"Stany={m['visited_str']} | Czas={m['time_str']}"
            )

        map_cache: dict[int, pygame.Surface] = {}
        idx = 0
        last_printed_idx = -1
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

            if idx not in map_cache:
                map_cache[idx] = render_map_surface(views[idx])

            m = format_view_metrics(idx, views[idx])
            if idx != last_printed_idx:
                print_view_to_console(idx, m)
                last_printed_idx = idx

            screen.fill(BG_PANEL)
            screen.blit(map_cache[idx], (0, 0))

            # Panel boczny
            px = map_w + 16
            py = 14
            box_w = panel_w - 32

            draw_text(screen, title_font, f"Widok {idx + 1} / {len(views)}", ACCENT, (px, py))
            py += 26
            draw_text(screen, title_font, m["title"], TEXT_MAIN, (px, py))
            py += 32

            # Karta parametrów algorytmu
            param_card = pygame.Rect(px, py, box_w, 86)
            pygame.draw.rect(screen, CARD_BG, param_card, border_radius=8)
            cy = py + 10
            for line in [
                f"Heurystyka: {m['heuristic']}",
                f"Parametry:  alpha = {m['alpha']}   |   beta = {m['beta']}",
                f"Rozmiar mapy: {width}x{height} ({total_cells} pól)",
            ]:
                draw_text(screen, small_font, line, TEXT_MAIN, (px + 12, cy))
                cy += 22
            py += 98

            # Karta wyników
            stats_card = pygame.Rect(px, py, box_w, 112)
            pygame.draw.rect(screen, CARD_BG, stats_card, border_radius=8)
            cy = py + 12
            for line in [
                f"Koszt ścieżki:    {m['cost_str']}",
                f"Węzłów na trasie: {m['path_len_str']}",
                f"Odwiedzone stany: {m['visited_str']}",
                f"Czas wykonania:   {m['time_str']}",
            ]:
                draw_text(screen, body_font, line, TEXT_MAIN, (px + 12, cy))
                cy += 24
            py += 126

            # Legenda
            draw_text(screen, body_font, "Legenda:", TEXT_MUTED, (px, py))
            py += 22
            legend_items = [
                (START, "Start (S)"),
                (GOAL, "Cel (G)"),
                (PATH, "Ścieżka"),
                (VISITED, "Odwiedzone stany"),
                (WALL, "Ściana"),
            ]
            for col, label_txt in legend_items:
                pygame.draw.rect(screen, col, pygame.Rect(px, py + 2, 16, 16))
                draw_text(screen, small_font, label_txt, TEXT_MAIN, (px + 24, py + 1))
                py += 21

            py += 10
            draw_text(screen, small_font, "← / → lub A / D : następny / poprzedni widok", TEXT_MUTED, (px, py))
            py += 18
            draw_text(screen, small_font, "1-9 : wybór widoku  |  ESC : wyjście", TEXT_MUTED, (px, py))

            pygame.display.flip()
            clock.tick(60)

        pygame.quit()