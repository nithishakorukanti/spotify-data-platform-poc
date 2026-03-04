# Spotify Data Platform POC

A focused backend/data-platform proof-of-concept for the Spotify Backend Engineer - Data Platform role.

## What it demonstrates
- Dependency-aware pipeline planning with cycle detection
- Dry-run mode for safe operational previews
- Retry behavior for transient job failures
- Stakeholder-readable markdown execution reports

## Structure
- `src/data_platform_poc/pipeline.py`: core orchestration logic
- `tests/test_pipeline.py`: unit tests for planning, retries, dry-run, and reporting
- `main.py`: runnable demo entrypoint

## Run
```bash
python main.py
```

## Test
```bash
set PYTHONPATH=src
python -m pytest tests/test_pipeline.py --cov=data_platform_poc --cov-report=term-missing -q
```

## Scope
In scope:
- Lightweight orchestration primitives for planning and safe execution behavior

Out of scope:
- External schedulers
- Real data warehouse integration
- Multi-tenant security and auth layers
