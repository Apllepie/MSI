import time
from pathlib import Path
from maze import Maze
from object import Robot, Algorytm

FILE_NAME = "labirynt3.txt"


def run_timed(func, *args, **kwargs):
    t0 = time.perf_counter()
    path, visited_nodes = func(*args, **kwargs)
    elapsed_ms = (time.perf_counter() - t0) * 1000
    return path, visited_nodes, elapsed_ms


def build_view(title, path, visited_nodes, time_ms, heuristic="-", alpha="-", beta="-"):
    return {
        "title": title,
        "path": path,
        "visited": visited_nodes,
        "cost": (len(path) - 1) if path else None,
        "visited_count": len(visited_nodes) if visited_nodes is not None else None,
        "time_ms": time_ms,
        "heuristic": heuristic,
        "alpha": alpha,
        "beta": beta,
    }


def main():
    file_path = Path(__file__).resolve().parent.parent / FILE_NAME
    labirynt = Maze(file_path)
    rob = Robot(labirynt.start_pos.x, labirynt.start_pos.y)

    views = [
        build_view("Labirynt (Start)", None, None, None)
    ]

    bfs_path, bfs_visited, bfs_ms = run_timed(
        rob.bfs_dfs, labirynt, Algorytm.BFS, return_visited_nodes=True
    )
    views.append(build_view("BFS", bfs_path, bfs_visited, bfs_ms))

    dfs_path, dfs_visited, dfs_ms = run_timed(
        rob.bfs_dfs, labirynt, Algorytm.DFS, return_visited_nodes=True
    )
    views.append(build_view("DFS", dfs_path, dfs_visited, dfs_ms))

    configs = [
        ("A* (Manhattan, a=1, b=1)", Robot.heuristic_manhattan, "Manhattan", 1.0, 1.0),
        ("A* (Manhattan, a=1, b=2)", Robot.heuristic_manhattan, "Manhattan", 1.0, 2.0),
        ("A* (Manhattan, a=0, b=1)", Robot.heuristic_manhattan, "Manhattan", 0.0, 1.0),
        ("A* (Euklidesowa, a=1, b=1)", Robot.heuristic_euclidean, "Euklidesowa", 1.0, 1.0),
    ]

    for title, h_func, h_name, alpha, beta in configs:
        path, visited_nodes, elapsed_ms = run_timed(
            rob.a_star, labirynt, h_func, alpha, beta, return_visited_nodes=True
        )
        views.append(
            build_view(
                title,
                path,
                visited_nodes,
                elapsed_ms,
                heuristic=h_name,
                alpha=alpha,
                beta=beta,
            )
        )

    labirynt.display_views_gui(views, cell_size=8)


if __name__ == "__main__":
    main()