#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
export MPLCONFIGDIR="$work/mpl"
extra=()
if [ "${CLPC_PYTHON:-0}" = 1 ]; then
  extra=(-DCLPC_PYTHON=ON "-Dpybind11_DIR=$(python -m pybind11 --cmakedir)")
fi
cmake -S cpp -B "$work/build" -DCMAKE_BUILD_TYPE=Release "${extra[@]}"
cmake --build "$work/build" --config Release
ctest --test-dir "$work/build" -C Release --output-on-failure
python -m unittest discover -s tests -v
if [ "${CLPC_PYTHON:-0}" = 1 ]; then
  PYTHONPATH="$work/build${PYTHONPATH:+:$PYTHONPATH}" python -c     'import _clpc_sim as c; assert c.evaluate_fixture(3.,2.,.8,.2,3.,1.,15.,False,False,True,True)==(.8,0); assert c.evaluate_fixture(16.,2.,.8,.2,3.,1.,15.,False,True,True,False)==(0.,2)'
fi
python research/smoke.py --out "$work/simulator_smoke.json"
cmp results/simulator_smoke.json "$work/simulator_smoke.json"
echo 'Foundation tests and byte-identical simulator smoke replay passed.'
