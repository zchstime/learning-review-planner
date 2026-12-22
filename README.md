<p align="center"><img src="assets/banner.svg" alt="Learning Review Planner" width="100%"></p>

# Learning Review Planner

> Schedule spaced reviews for notes and flashcards using a transparent local algorithm.

[![CI](https://github.com/zchstime/learning-review-planner/actions/workflows/ci.yml/badge.svg)](https://github.com/zchstime/learning-review-planner/actions/workflows/ci.yml) [![Python](https://img.shields.io/badge/python-3.11%2B-3776AB)](pyproject.toml) [![Dependencies](https://img.shields.io/badge/runtime_dependencies-0-16a34a)](pyproject.toml) [![MIT](https://img.shields.io/badge/license-MIT-f59e0b)](LICENSE)

Learning Review Planner is a compact, privacy-friendly command-line utility built around one recurring workflow. It runs without an account or API key, keeps its decisions inspectable, and produces portable output you can use immediately.

## Why it is useful

Schedule spaced reviews for notes and flashcards using a transparent local algorithm. Instead of hiding simple analysis behind a hosted service, it keeps data local and shows the evidence behind every recommendation.

## Highlights

- SM-2 inspired scheduling
- CSV import and export
- Due and overdue queues
- Inspectable interval calculations
- Zero third-party runtime dependencies

## Quick start

```bash
git clone https://github.com/zchstime/learning-review-planner.git
cd learning-review-planner
python -m pip install -e .

review-plan examples/cards.csv --date 2026-09-07
```

Use the synthetic [`examples/`](examples/) data for a safe first run. Run `review-plan --help` for the complete command reference.

### Record a review

```bash
review-plan examples/cards.csv --review "Python context managers" --quality 5 \
  --date 2026-09-07 --output updated-cards.csv
review-plan updated-cards.csv --date 2026-09-15
```

`--review` selects an exact, unique `item`. Supply a rating from 0 to 5 and a new
output path. The export records the rating and review date, recalculates the
interval and ease, and retains the other cards and columns. It never writes to
the original CSV or overwrites an existing export. If no date is supplied,
today is used. Without `--review`, the command still produces the Markdown queue.

## Design

```text
local input → deterministic analysis → cited findings → portable report
```

The default workflow performs no network requests and does not silently modify source data. The implementation is deliberately small enough to audit, teach from, and extend.

## Test

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

GitHub Actions tests Python 3.11, 3.12, and 3.13.

## Roadmap

- Additional import and export formats
- More community-provided edge-case fixtures
- Stable machine-readable report schemas
- Optional plugin hooks while keeping the core dependency-free

If this tool saves you time, **star the repository** and share the workflow you want next. Contributions are welcome—start with the open `good first issue`.

## Community and security

See [CONTRIBUTING.md](CONTRIBUTING.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), and [SECURITY.md](SECURITY.md). Never put private data or real credentials in an issue.

## License

[MIT](LICENSE) © 2026 zchstime
