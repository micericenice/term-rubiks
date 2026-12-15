import json
import msvcrt
import os
import random
import time

FACES = ["R", "L", "U", "D", "F", "B"]
MODIFIERS = ["", "'", "2"]
OPPOSITES = {"R": "L", "L": "R", "U": "D", "D": "U", "F": "B", "B": "F"}
SOLVES_FILE = os.path.join(os.path.dirname(__file__), "solves.json")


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
        "\nControls: Press [SPACE] to start/stop, [+] +2, [D] DNF, [X] Delete Last, or [Q] to quit."
    )
    print_stats(solves)

    while True:
        scramble = generate_scramble()
        print(f"\nScramble: {scramble}")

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

        start = time.perf_counter()
        while True:
            elapsed = time.perf_counter() - start
            print(f"\rTime: {elapsed:.3f}s  ", end="", flush=True)
            if msvcrt.kbhit() and msvcrt.getch() == b" ":
                break
            time.sleep(0.01)

        final_time = round(time.perf_counter() - start, 3)
        solves.append({"time": final_time, "scramble": scramble, "penalty": None})
        save_solves(solves)
        print(f"\rSolved in: {final_time:.3f}s!   ")
        print_stats(solves)


if __name__ == "__main__":
    run_timer()
