# tidyagent

An agent that turns a messy CSV into clean data plus a standalone, rerunnable pandas cleaning script — by writing code, executing it in a sandbox, validating the result against a schema, and rewriting its own code until it passes.

The model never edits the data directly. It only writes code. Code is auditable, reproducible, and rerunnable on next month's file.

## Status

Pre-alpha, under active development. Nothing is implemented yet — this is the project skeleton.

## Install

```bash
uv sync --all-extras
```

## Usage (planned)

```bash
tidyagent clean transactions_march.csv \
  --goal "clean table of transactions: date, description, amount (GBP, negative=debit), country" \
  --budget-usd 0.50

tidyagent rerun runs/2026-07-18_transactions_march/ transactions_april.csv
```

## Development

```bash
uv run ruff check .
uv run pyright
uv run pytest
```

## License

MIT
