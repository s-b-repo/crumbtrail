#!/bin/sh
# Builds the interpreter if needed, then runs the game with single-key input.
cd "$(dirname "$0")" || exit 1
[ -x ./malbolge ] || cc -O2 -o malbolge malbolge.c || exit 1
if [ -t 0 ]; then
  old=$(stty -g)
  trap 'stty "$old"; printf "\033[?25h\n"' EXIT
  trap 'exit 130' INT TERM
  stty -icanon -echo
  printf '\033[?25l'
fi
./malbolge crumbtrail.mal
