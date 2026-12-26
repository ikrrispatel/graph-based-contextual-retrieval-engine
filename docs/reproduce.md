# Reproduce the study

Use a clean project checkout from its root. The frozen lock targets CPython 3.13. Reference host Apple M4 Pro, 24 GiB, Python 3.13.18, uv 0.13.15. CPU execution only. Wheels must be available. No Docker daemon, Rust compilation, PyTorch installation or external service needed.

~~~sh
uv sync --locked --no-build
./fetch.sh
uv run --frozen ruff format --check .
uv run --frozen ruff check .
uv run --frozen mypy --check-untyped-defs passageway
uv run --frozen python -m pytest -q --cov=passageway --cov-branch
uv audit --locked
uv run --frozen python -m passageway.report | diff - reports/results.md
~~~

Rebuild with empty measured database paths. Each command writes aggregate data to standard output. Capture new results separately to preserve the recorded run. Avoid competing tasks when timing. Downloaded artifacts stay in data/. Do not distribute this directory.

~~~sh
for corpus in scifact hotpot; do
  uv run --frozen python -m passageway.capacity "$corpus" > "data/$corpus-capacity.json"
done
for corpus in hotpot scifact; do
  uv run --frozen python -m passageway.study "$corpus" > "data/$corpus.json"
done
uv run --frozen python -m passageway.diagnose > data/subgroups.json
uv run --frozen python profile_diffusion.py > data/diffusion.txt
~~~

For a new Markdown report, create data/replay/reports and copy the two new study JSON files there. Run the renderer with the checkout on PYTHONPATH from data/replay. The renderer takes its two inputs from the reports directory of its working directory. Timing and memory will vary. Compare metrics, split counts, matched differences, failures and model hashes first. The CI job skips download-dependent tests on pull requests and adds the real model and corpus tests on pushes. Report tests do not retrain models or run the full experiment.

The capacity runner refuses to overwrite an existing measured index. To repeat in a fresh working directory, provide the same four data files and references/annotations.json, and set PYTHONPATH to the checkout. Profiles and experiments require local disk for SQLite WAL and temporary rebuilt indexes.
