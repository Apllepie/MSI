from pathlib import Path
import time
from maze import Maze
from object import Robot

FILE_NAME = "labirynt1.txt"


def print_cost(path):
    """Wyświetla koszt ścieżki (długość trasy w krokach)."""
    if path:
        print(f"Koszt ścieżki: {len(path) - 1} kroków.")
    else:
        print("Nie znaleziono ścieżki.")


def measure_run(func, *args, **kwargs):
    """Mierzy czas wykonania algorytmu w milisekundach i zwraca (ścieżka, stany, czas_ms)."""
    start_time = time.perf_counter()
    path, visited = func(*args, **kwargs)
    elapsed_ms = (time.perf_counter() - start_time) * 1000
    return path, visited, elapsed_ms


def main():
    FILE_PATH = Path(__file__).resolve().parent.parent / FILE_NAME

    try:
        labirynt = Maze(FILE_PATH)
    except Exception as e:
        print(f"Błąd podczas wczytywania labiryntu: {e}")
        return

    print(f"Wczytano mapę: {FILE_NAME}")
    print(f"Pozycja Start (S): {labirynt.start_pos} | Pozycja Cel (G): {labirynt.goal_pos}\n")

    rob = Robot(labirynt.start_pos.x, labirynt.start_pos.y)

    # Lista wszystkich konfiguracji z instrukcji projektowej
    # Format: (nazwa_algorytmu, nazwa_heurystyki, funkcja_heurystyki, alpha, beta)
    configs = [
        ("BFS", "-", None, None, None),
        ("DFS", "-", None, None, None),
        ("A*", "Manhattan", Robot.heuristic_manhattan, 1, 0),
        ("A*", "Manhattan", Robot.heuristic_manhattan, 1, 0.1),
        ("A*", "Manhattan", Robot.heuristic_manhattan, 1, 0.5),
        ("A*", "Manhattan", Robot.heuristic_manhattan, 1, 1),
        ("A*", "Manhattan", Robot.heuristic_manhattan, 1, 2),
        ("A*", "Manhattan", Robot.heuristic_manhattan, 1, 5),
        ("A*", "Manhattan", Robot.heuristic_manhattan, 0, 1),
        ("A*", "Euklidesowa", Robot.heuristic_euclidean, 1, 0),
        ("A*", "Euklidesowa", Robot.heuristic_euclidean, 1, 0.1),
        ("A*", "Euklidesowa", Robot.heuristic_euclidean, 1, 0.5),
        ("A*", "Euklidesowa", Robot.heuristic_euclidean, 1, 1),
        ("A*", "Euklidesowa", Robot.heuristic_euclidean, 1, 2),
        ("A*", "Euklidesowa", Robot.heuristic_euclidean, 1, 5),
        ("A*", "Euklidesowa", Robot.heuristic_euclidean, 0, 1),
    ]

    results = []
    sample_paths = {}

    for alg, h_name, h_func, alpha, beta in configs:
        if alg == "BFS":
            path, visited, time_ms = measure_run(rob.bfs, labirynt)
        elif alg == "DFS":
            path, visited, time_ms = measure_run(rob.dfs, labirynt)
        else:
            path, visited, time_ms = measure_run(rob.a_star, labirynt, h_func, alpha, beta)

        cost = len(path) - 1 if path else None
        results.append((alg, h_name, alpha, beta, cost, visited, time_ms))

        # Zapisanie wybranych tras do wizualizacji na końcu
        if (alg, h_name, alpha, beta) in [
            ("BFS", "-", None, None),
            ("DFS", "-", None, None),
            ("A*", "Manhattan", 1, 1),
            ("A*", "Manhattan", 0, 1),
        ]:
            sample_paths[f"{alg} ({h_name}, a={alpha}, b={beta})"] = path

    # Wyświetlenie zbiorczej tabeli wyników
    header = f"{'Algorytm':<10} | {'Heurystyka':<12} | {'alpha':<6} | {'beta':<6} | {'Koszt':<7} | {'Stany':<8} | {'Czas [ms]':<10}"
    print("=" * len(header))
    print(header)
    print("-" * len(header))

    for alg, h_name, alpha, beta, cost, visited, time_ms in results:
        a_str = str(alpha) if alpha is not None else "-"
        b_str = str(beta) if beta is not None else "-"
        c_str = str(cost) if cost is not None else "Brak"
        print(f"{alg:<10} | {h_name:<12} | {a_str:<6} | {b_str:<6} | {c_str:<7} | {visited:<8} | {time_ms:<10.3f}")

    print("=" * len(header))

    # Wizualizacja wybranych ścieżek
    for label, path in sample_paths.items():
        print(f"\n--- Wizualizacja: {label} ---")
        labirynt.display_maze(path=path)
        print_cost(path)


if __name__ == "__main__":
    main()