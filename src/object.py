from collections import deque, namedtuple
from enum import Enum
import heapq
import math

Punkt = namedtuple("Punkt", ["x", "y"])


class Algorytm(Enum):
    BFS = 1
    DFS = 2


class Object:
    def __init__(self, x: int, y: int):
        self.position = Punkt(x, y)

    def set_pos(self, pos: Punkt):
        self.position = pos


class Goal(Object):
    def check_pos(self, pos: Punkt) -> bool:
        return pos.x == self.position.x and pos.y == self.position.y


class Robot(Object):
    def get_neighbors(self, maze, pos: Punkt = None) -> list[Punkt]:
        """Zwraca dozwolonych sąsiadów dla podanej pozycji (lub pozycji robota)."""
        curr = pos if pos is not None else self.position
        x, y = curr.x, curr.y

        potentials = [
            Punkt(x, y - 1),  # Góra
            Punkt(x, y + 1),  # Dół
            Punkt(x - 1, y),  # Lewo
            Punkt(x + 1, y),  # Prawo
        ]

        valid_neighbors = []
        height = len(maze.grid)
        width = len(maze.grid[0]) if height > 0 else 0

        for p in potentials:
            if 0 <= p.y < height and 0 <= p.x < width:
                if maze.grid[p.y][p.x] != "1":
                    valid_neighbors.append(p)

        return valid_neighbors

    def reconstruct_path(self, parent: dict, start: Punkt, goal: Punkt) -> list[Punkt]:
        """Odtwarza ścieżkę od S do G na podstawie słownika poprzedników."""
        path = []
        curr = goal
        while curr is not None:
            path.append(curr)
            curr = parent.get(curr)
        path.reverse()
        return path

    @staticmethod
    def heuristic_manhattan(pos: Punkt, goal: Punkt) -> float:
        """Odległość Manhattan: |x_n - x_G| + |y_n - y_G|."""
        return abs(pos.x - goal.x) + abs(pos.y - goal.y)

    @staticmethod
    def heuristic_euclidean(pos: Punkt, goal: Punkt) -> float:
        """Odległość Euklidesowa: sqrt((x_n - x_G)^2 + (y_n - y_G)^2)."""
        return math.sqrt((pos.x - goal.x) ** 2 + (pos.y - goal.y) ** 2)

    def bfs_dfs(self, maze, algorytm: Algorytm, return_visited_nodes: bool = False):
        """Wspólna pętla dla BFS i DFS — różnica sprowadza się do kolejki FIFO vs LIFO."""
        start = maze.start_pos
        goal = maze.goal_pos

        frontier = deque([start])
        visited = {start}
        parent = {start: None}
        visited_count = 0

        while frontier:
            # popleft() = BFS (FIFO), pop() = DFS (LIFO)
            curr = frontier.popleft() if algorytm == Algorytm.BFS else frontier.pop()
            visited_count += 1

            if curr == goal:
                extra = visited if return_visited_nodes else visited_count
                return self.reconstruct_path(parent, start, goal), extra

            for neighbor in self.get_neighbors(maze, curr):
                if neighbor not in visited:
                    visited.add(neighbor)
                    parent[neighbor] = curr
                    frontier.append(neighbor)

        extra = visited if return_visited_nodes else visited_count
        return None, extra

    def bfs(self, maze, return_visited_nodes: bool = False):
        return self.bfs_dfs(maze, Algorytm.BFS, return_visited_nodes=return_visited_nodes)

    def dfs(self, maze, return_visited_nodes: bool = False):
        return self.bfs_dfs(maze, Algorytm.DFS, return_visited_nodes=return_visited_nodes)

    def a_star(
        self,
        maze,
        heuristic,
        alpha: float = 1.0,
        beta: float = 1.0,
        return_visited_nodes: bool = False,
    ):
        """
        Uogólniony algorytm A*: f(n) = alpha * g(n) + beta * h(n).
        Zwraca (ścieżka, odwiedzone_stany) lub (ścieżka, zbiór_odwiedzonych_punktów).
        """
        start = maze.start_pos
        goal = maze.goal_pos

        counter = 0
        start_f = beta * heuristic(start, goal)
        open_set = [(start_f, counter, start)]

        closed_set = set()
        parent = {start: None}
        g_score = {start: 0}
        visited_count = 0

        while open_set:
            _, _, curr = heapq.heappop(open_set)

            if curr in closed_set:
                continue

            closed_set.add(curr)
            visited_count += 1

            if curr == goal:
                extra = closed_set if return_visited_nodes else visited_count
                return self.reconstruct_path(parent, start, goal), extra

            for neighbor in self.get_neighbors(maze, curr):
                if neighbor in closed_set:
                    continue

                tentative_g = g_score[curr] + 1

                if tentative_g < g_score.get(neighbor, float("inf")):
                    parent[neighbor] = curr
                    g_score[neighbor] = tentative_g
                    f_score = alpha * tentative_g + beta * heuristic(neighbor, goal)

                    counter += 1
                    heapq.heappush(open_set, (f_score, counter, neighbor))

        extra = closed_set if return_visited_nodes else visited_count
        return None, extra