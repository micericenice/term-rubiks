import msvcrt
import random
import time

FACES = ["R", "L", "U", "D", "F", "B"]
MODIFIERS = ["", "'", "2"]
OPPOSITES = {"R": "L", "L": "R", "U": "D", "D": "U", "F": "B", "B": "F"}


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


def run_timer():
    print("\nPress [SPACE] to start/stop, or [Q] to quit.")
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

        start = time.perf_counter()
        while True:
            elapsed = time.perf_counter() - start
            print(f"\rTime: {elapsed:.3f}s  ", end="", flush=True)
            if msvcrt.kbhit() and msvcrt.getch() == b" ":
                break
            time.sleep(0.01)

        final_time = time.perf_counter() - start
        print(f"\rSolved in: {final_time:.3f}s!   ")


if __name__ == "__main__":
    run_timer()
