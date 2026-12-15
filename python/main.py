import json
import msvcrt
import os
import random
import subprocess
import time

FACES = ["R", "L", "U", "D", "F", "B"]
MODIFIERS = ["", "'", "2"]
OPPOSITES = {"R": "L", "L": "R", "U": "D", "D": "U", "F": "B", "B": "F"}
SOLVES_FILE = os.path.join(os.path.dirname(__file__), "solves.json")

COLORS = {
    "U": "\033[47m \033[0m",  # white
    "D": "\033[43m \033[0m",  # yellow
    "F": "\033[42m \033[0m",  # green
    "B": "\033[44m \033[0m",  # blue
    "L": "\033[48;5;208m \033[0m",  # orange
    "R": "\033[41m \033[0m",  # red
}

ADJACENT = {
    "U": [("B", [2, 1, 0]), ("R", [2, 1, 0]), ("F", [2, 1, 0]), ("L", [2, 1, 0])],
    "D": [("F", [6, 7, 8]), ("R", [6, 7, 8]), ("B", [6, 7, 8]), ("L", [6, 7, 8])],
    "F": [("U", [6, 7, 8]), ("R", [0, 3, 6]), ("D", [2, 1, 0]), ("L", [8, 5, 2])],
    "B": [("U", [2, 1, 0]), ("L", [0, 3, 6]), ("D", [6, 7, 8]), ("R", [8, 5, 2])],
    "L": [("U", [0, 3, 6]), ("F", [0, 3, 6]), ("D", [0, 3, 6]), ("B", [8, 5, 2])],
    "R": [("U", [8, 5, 2]), ("B", [0, 3, 6]), ("D", [8, 5, 2]), ("F", [8, 5, 2])],
}


def make_solved_cube():
    return {face: [face] * 9 for face in FACES}


def rotate_face_cw(stickers):
    return [
        stickers[6],
        stickers[3],
        stickers[0],
        stickers[7],
        stickers[4],
        stickers[1],
        stickers[8],
        stickers[5],
        stickers[2],
    ]


def apply_quarter_turn(cube, face):
    cube[face] = rotate_face_cw(cube[face])
    adj = ADJACENT[face]
    saved = [cube[adj[-1][0]][i] for i in adj[-1][1]]
    for idx in range(len(adj) - 1, 0, -1):
        curr_f, curr_idx = adj[idx]
        prev_f, prev_idx = adj[idx - 1]
        for c_i, p_i in zip(curr_idx, prev_idx):
            cube[curr_f][c_i] = cube[prev_f][p_i]
    first_f, first_idx = adj[0]
    for f_i, val in zip(first_idx, saved):
        cube[first_f][f_i] = val


def scramble_cube(scramble_str):
    cube = make_solved_cube()
    for move in scramble_str.split():
        face = move[0]
        turns = 2 if move.endswith("2") else (3 if move.endswith("'") else 1)
        for _ in range(turns):
            apply_quarter_turn(cube, face)
    return cube


def print_cube_net(cube):
    pad = "       "
    for r in range(3):
        print(pad + "".join(COLORS[cube["U"][r * 3 + c]] for c in range(3)))
    print()
    for r in range(3):
        row = []
        for f in ["L", "F", "R", "B"]:
            row.append("".join(COLORS[cube[f][r * 3 + c]] for c in range(3)))
        print(" ".join(row))
    print()
    for r in range(3):
        print(pad + "".join(COLORS[cube["D"][r * 3 + c]] for c in range(3)))


def generate_scramble(length=20):
    moves = []
    while len(moves) < length:
        face = random.choice(FACES)
        if moves and moves[-1][0] == face:
            continue
        if len(moves) >= 2 and moves[-1][0] == OPPOSITES[face] and moves[-2][0] == face:
            continue
        moves.append(face + random.choice(MODIFIERS))
    return " ".join(moves)


def load_solves():
    if not os.path.exists(SOLVES_FILE):
        return []
    with open(SOLVES_FILE, "r") as f:
        return json.load(f)


def save_solves(solves):
    with open(SOLVES_FILE, "w") as f:
        json.dump(solves, f, indent=2)


def effective_time(solve):
    if solve.get("penalty") == "DNF":
        return float("inf")
    return solve["time"] + (2.0 if solve.get("penalty") == "+2" else 0.0)


def format_solve(solve):
    if solve.get("penalty") == "DNF":
        return "DNF"
    t = effective_time(solve)
    suffix = "+" if solve.get("penalty") == "+2" else ""
    return f"{t:.3f}s{suffix}"


def calc_wca_avg(solves, n):
    if len(solves) < n:
        return "-"
    recent = [effective_time(s) for s in solves[-n:]]
    if recent.count(float("inf")) >= 2:
        return "DNF"
    trimmed = sorted(recent)[1:-1]
    return f"{sum(trimmed) / len(trimmed):.3f}s"


def print_stats(solves):
    if not solves:
        print("Stats: No solves yet.")
        return
    valid = [effective_time(s) for s in solves if effective_time(s) != float("inf")]
    best = f"{min(valid):.3f}s" if valid else "DNF"
    ao5 = calc_wca_avg(solves, 5)
    ao12 = calc_wca_avg(solves, 12)
    print(f"Best: {best} | ao5: {ao5} | ao12: {ao12} | Solves: {len(solves)}")


def run_timer():
    solves = load_solves()
    print(
        "\nControls: Press [SPACE] to start/stop, [+] +2, [D] DNF, [X] Delete Last, [H] Hint, or [Q] to quit."
    )
    print_stats(solves)

    while True:
        scramble = generate_scramble()
        print(f"\nScramble: {scramble}")
        cube = scramble_cube(scramble)
        print_cube_net(cube)

        while True:
            if msvcrt.kbhit():
                key = msvcrt.getch()
                if key == b" ":
                    break
                elif key in (b"q", b"Q"):
                    return
                elif key == b"+" and solves:
                    solves[-1]["penalty"] = (
                        None if solves[-1].get("penalty") == "+2" else "+2"
                    )
                    save_solves(solves)
                    print(f"Updated last solve -> {format_solve(solves[-1])}")
                    print_stats(solves)
                elif key in (b"d", b"D") and solves:
                    solves[-1]["penalty"] = (
                        None if solves[-1].get("penalty") == "DNF" else "DNF"
                    )
                    save_solves(solves)
                    print(f"Updated last solve -> {format_solve(solves[-1])}")
                    print_stats(solves)
                elif key in (b"x", b"X") and solves:
                    removed = solves.pop()
                    save_solves(solves)
                    print(f"Deleted solve ({format_solve(removed)})")
                    print_stats(solves)
                elif key in (b"h", b"H"):
                    exe = os.path.join(
                        os.path.dirname(__file__), "..", "cpp", "solver.exe"
                    )
                    if os.path.exists(exe):
                        hint = subprocess.check_output(
                            [exe, scramble], text=True
                        ).strip()
                        print(f"White cross hint (c++): {hint}")
                    else:
                        print("compile cpp/solver.cpp first")

        insp_start = time.perf_counter()
        auto_penalty = None
        while True:
            insp_elapsed = time.perf_counter() - insp_start
            if insp_elapsed >= 17.0:
                auto_penalty = "DNF"
                print(
                    "\rInspection: DNF! (press SPACE for next)   ", end="", flush=True
                )
            elif insp_elapsed >= 15.0:
                auto_penalty = "+2"
                print(
                    f"\rInspection: +2 ({insp_elapsed:.1f}s) - press space ",
                    end="",
                    flush=True,
                )
            elif insp_elapsed >= 12.0:
                print(
                    f"\rInspection: {15.0 - insp_elapsed:.1f}s [12s!]      ",
                    end="",
                    flush=True,
                )
            elif insp_elapsed >= 8.0:
                print(
                    f"\rInspection: {15.0 - insp_elapsed:.1f}s [8s!]       ",
                    end="",
                    flush=True,
                )
            else:
                print(
                    f"\rInspection: {15.0 - insp_elapsed:.1f}s            ",
                    end="",
                    flush=True,
                )

            if msvcrt.kbhit() and msvcrt.getch() == b" ":
                break
            time.sleep(0.05)

        if auto_penalty == "DNF":
            solves.append({"time": 0.0, "scramble": scramble, "penalty": "DNF"})
            save_solves(solves)
            print("\rResult: DNF (Inspection > 17s)          ")
            print_stats(solves)
            continue

        start = time.perf_counter()
        while True:
            elapsed = time.perf_counter() - start
            print(f"\rTime: {elapsed:.3f}s  ", end="", flush=True)
            if msvcrt.kbhit() and msvcrt.getch() == b" ":
                break
            time.sleep(0.01)

        final_time = round(time.perf_counter() - start, 3)
        solves.append(
            {"time": final_time, "scramble": scramble, "penalty": auto_penalty}
        )
        save_solves(solves)
        suffix = " (+2 inspection)" if auto_penalty == "+2" else ""
        print(f"\rSolved in: {final_time:.3f}s!{suffix}!   ")
        print_stats(solves)


if __name__ == "__main__":
    run_timer()
