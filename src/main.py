import time
from pathlib import Path
from maze import Maze
from object import Robot, Algorytm

FILE_NAME = "labirynt4.txt"


def run_timed(func, *args, **kwargs):
    t0 = time.perf_counter()
    path, visited = func(*args, **kwargs)
    elapsed_ms = (time.perf_counter() - t0) * 1000
    return path, visited, elapsed_ms


def main():
    file_path = Path(__file__).resolve().parent.parent / FILE_NAME
    labirynt = Maze(file_path)
    rob = Robot(labirynt.start_pos.x, labirynt.start_pos.y)

    views = [
        {
            "title": "Labirynt (Start)",
            "path": None,
            "visited": None,
            "cost": None,
            "visited_count": None,
            "time_ms": None,
        }
    ]

    bfs_path, bfs_visited, bfs_ms = run_timed(rob.bfs_dfs, labirynt, Algorytm.BFS)
    views.append({
        "title": "BFS",
        "path": bfs_path,
        "visited": None,
        "cost": len(bfs_path) - 1 if bfs_path else None,
        "visited_count": bfs_visited,
        "time_ms": bfs_ms,
    })

    dfs_path, dfs_visited, dfs_ms = run_timed(rob.bfs_dfs, labirynt, Algorytm.DFS)
    views.append({
        "title": "DFS",
        "path": dfs_path,
        "visited": None,
        "cost": len(dfs_path) - 1 if dfs_path else None,
        "visited_count": dfs_visited,
        "time_ms": dfs_ms,
    })

    astar_path, astar_visited, astar_ms = run_timed(
        rob.a_star, labirynt, Robot.heuristic_manhattan, 1.0, 1.0
    )
    views.append({
        "title": "A* (Manhattan, a=1, b=1)",
        "path": astar_path,
        "visited": None,
        "cost": len(astar_path) - 1 if astar_path else None,
        "visited_count": astar_visited,
        "time_ms": astar_ms,
    })

    labirynt.display_views_gui(views, cell_size=8)


if __name__ == "__main__":
    main()