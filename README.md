# CRUMBTRAIL

A playable terminal maze game implemented in [Malbolge](https://en.wikipedia.org/wiki/Malbolge), complete with a minimal C reference interpreter and the generator toolchain that compiles and synthesizes the 59,049-trit program.

```text
C R U M B T R A I L

m you, eating every crumb .
C cat, follows your scent trail
S shadow, copies your every step
wasd or arrows move, q quits
00 of 60 crumbs

###############
#C..#.....#..S#
#.#.#.###.#.#.#
#...#.....#...#
#.#.###.###.#.#
#.............#
#.#.#.#.#.#.#.#
#...#. m..#...#
###############
```

## Play

```sh
./play.sh
```

`play.sh` compiles `malbolge.c` if `./malbolge` does not exist yet, switches the terminal into raw single-key mode, and launches `./malbolge crumbtrail.mal`.

### Controls & Rules

- **Move:** `w`/`a`/`s`/`d`, arrow keys, or `h`/`j`/`k`/`l`
- **Quit:** `q`
- **Goal:** Collect all 60 crumbs (`.`) to win (`YOU WIN!`).
- **Enemies:**
  - `C` (**cat**) follows the scent trail you leave behind, moving on 3 out of every 4 turns.
  - `S` (**shadow**) copies every move you make.
  - Colliding with either enemy ends the game (`CAUGHT!`).

### Run the Included Winning Sequence

```sh
cc -O2 -o malbolge malbolge.c
./malbolge crumbtrail.mal < generator/win.txt
```

## Project Layout

- `crumbtrail.mal` — The 59,049-character Malbolge game program.
- `malbolge.c` — Reference Malbolge interpreter in C (also supports `-t <target.txt>` to run raw target memory images before full synthesis).
- `play.sh` — Builds the interpreter if needed and runs the game with single-key terminal input.
- `generator/` — Toolchain used to build and verify `crumbtrail.mal`:
  - `build.py` — Generates a symmetric 64-tile maze (`maze.json`), compiles the game logic from a custom Malbolge DSL, places code and state snippets into upper memory, and writes memory cell constraints to `target.txt`.
  - `frame.py` / `frame.txt` — Builds the initial ANSI screen frame printed at startup.
  - `gen.cpp` — C++/OpenMP beam-search solver that bootstraps upper memory, synthesizes all constrained cells from `target.txt`, emits the startup frame printer, and writes a valid Malbolge source file.
  - `play.py` — Reference Python game model and automated verifier that compares the interpreter's ANSI output against the reference simulation.
  - `maze.json` — Maze layout and starting coordinates for the included build.
  - `target.txt` — Compiled memory constraints for the included build.
  - `win.txt` — A 79-move winning input sequence.

## Verifying & Rebuilding

Run the automated verifier against the compiled Malbolge program (or against the raw target image with `../malbolge -t target.txt`):

```sh
cd generator
python3 play.py 1 5 ../malbolge ../crumbtrail.mal
```

To regenerate the maze, target constraints, and initial frame:

```sh
cd generator
python3 build.py [seed] [sreg]
python3 frame.py
```

To compile and run the Malbolge synthesizer:

```sh
cd generator
g++ -O3 -fopenmp -o gen gen.cpp
./gen <K> <seed> ../crumbtrail.mal <slack> <beam_width> <want>
```
