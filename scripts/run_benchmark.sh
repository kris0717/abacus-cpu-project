#!/usr/bin/env bash
set -euo pipefail
materials_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
core_repo=${1:-"$materials_root/../abacus-develop"}
baseline_repo=${2:-"$materials_root/../abacus-baseline"}
out_dir=${3:-"$materials_root/data/reproduction"}
python3 "$materials_root/scripts/reproduce_abacus_bench.py" \
  --baseline "$baseline_repo/build/abacus_pw_para" \
  --candidate "$core_repo/build/abacus_pw_para" \
  --pseudo-dir "$core_repo/tests/PP_ORB" \
  --out "$out_dir" --omp 1 2 4 --reps 3
