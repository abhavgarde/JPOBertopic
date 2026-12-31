#!/usr/bin/env bash
set -euo pipefail
export MPLCONFIGDIR="$PWD/private/mpl" NUMBA_CACHE_DIR="$PWD/private/numba" HF_HUB_OFFLINE=1
python collect.py
python screen.py
python dates.py
bash weights.sh
python embed.py
python tail_check.py encode
python model.py
python trends.py
python mesh.py
python tail_check.py
python model.py sensitivity
python consolidate.py
python trends.py
python review.py
python verify.py
python diagnostics.py
python primary.py
python domains_by_decade.py
"${METRICS_PYTHON:-.metrics/bin/python}" compare_metrics.py
python flow.py
python figures.py
python explorer.py
python supplement.py
python stats.py
python paper_figures.py
python build_manuscript.py
python review_page.py
python overlap.py
