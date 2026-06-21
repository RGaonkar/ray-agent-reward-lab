# Contributing

This project is an early research/demo artifact for reward stress testing in agentic
post-training workflows.

Contributions are welcome if they keep the project:

- public-safe and synthetic by default;
- reproducible from checked-in commands;
- explicit about reward metrics versus hidden task quality;
- compatible with both local debugging and Ray-backed rollout fanout.

## Development

```bash
python -m pip install -e ".[dev]"
pytest -q
ruff check .
```

Please include tests for behavior changes and avoid adding private datasets, credentials, or
employer-specific details.
