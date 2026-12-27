#!/bin/sh
# Recreate a user-space R prefix if this laptop needs it, then run the pipeline.
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
if [ -d "$HOME/Library/Frameworks/R.framework" ]; then
  mkdir -p /tmp/R-frameworks-x
  ln -sfn "$HOME/Library/Frameworks/R.framework" /tmp/R-frameworks-x/R.framework
  export PATH="/tmp/R-frameworks-x/R.framework/Resources/bin:$PATH"
  export R_LIBS_USER="${R_LIBS_USER:-$HOME/Library/R/4.6/library}"
  unset R_HOME
fi
python3 src/01_ingest.py
python3 src/02_rca.py
python3 src/03_complexity.py
Rscript src/02_rca.R
python3 src/assert_practice_m.py
Rscript src/03_complexity.R
Rscript src/04_proximity_density.R
Rscript src/05_robustness.R
Rscript src/06_simulate_entry.R
python3 src/plot_demo_fitness.py
echo "done"
