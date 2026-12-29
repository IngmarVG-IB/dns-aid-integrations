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

The Mastra package needs Node.js 22.13 or later. Its tests run the real dns-aid
server, so they also need a Python with `test/requirements.txt` installed:

```sh
cd packages/mastra-dns-aid
uv venv && uv pip install -r test/requirements.txt
npm ci
npm run build
DNS_AID_PYTHON="$PWD/.venv/bin/python" npm test
```

To update a Python package's dependencies, run `uv lock --upgrade` in its directory.
Tests use mocks and dns-aid's in-memory backend. They never touch real DNS.
