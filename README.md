# DNS-AID integrations

DNS-AID agent discovery and publishing for AI agent frameworks. Each directory
in `packages/` is a separate package built on [dns-aid](https://pypi.org/project/dns-aid/).

## Development

Every package has its own lock file, because the frameworks pin conflicting
dependencies and cannot share one environment. CI tests each package that has one.

Python packages need [uv](https://docs.astral.sh/uv/):

```sh
cd packages/google-adk-dns-aid
uv sync --locked
uv run ruff check .
uv run pytest tests
```

To update a package's dependencies, run `uv lock --upgrade` in its directory.
Tests use mocks and dns-aid's in-memory backend. They never touch real DNS.
