# CLAUDE.md

## Project Overview

This repository is a structured paper knowledge base for AI/deep learning,
ocean data assimilation, and ocean forecasting. Python scripts collect papers,
validate metadata, and generate Markdown indexes; it is not a model-training
codebase.

## Source Of Truth

Each paper lives at `papers/<year>/<arxiv-id>/abstract.md`. The directory name
should use the normalized arXiv ID when available. DOI-only and OpenReview entries require a validated source URL. `abstract.md` is the only content
file and contains YAML front matter plus the Chinese paper analysis.

Generated data flows as follows:

```text
papers/*/*/abstract.md
  -> scripts/site_generation/build.py
  -> _data/papers.json
  -> compact README.md and task/method/application/year indexes
```

Do not create `summary.md`. Do not hand-edit generated index tables when the
corresponding generator can update them.

## Validation

```bash
pip install -r scripts/requirements-core.txt
python -m compileall -q scripts
python -m unittest discover -s scripts/tests -v
python scripts/site_generation/build.py
python scripts/run_tests.py --offline
```

After adding or editing paper metadata, run `python scripts/site_generation/build.py`
and commit its output. New candidates must remain `review_status: pending` until a
maintainer approves them with `scripts/collection/review_candidate.py`.

The scheduled queue is `_data/radar.json`; use `python -m scripts.collection.review_radar` to curate it. Never treat automated analyses as human approval.

PDF files and local collection caches are excluded by `.gitignore`.
