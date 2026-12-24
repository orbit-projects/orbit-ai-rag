# Development guide

This repository owns provider-neutral retrieval-augmented generation data contracts and composition
interfaces. Read [the architecture guide](architecture.md) before changing public behavior. Keep
storage implementations in `orbit-vector` or `orbit-search`, and provider transports and error
translation in their respective adapters.

## Environment

Use Python 3.11 through 3.14. From the Orbit workspace root, install the sibling contracts package
and this package with its development tools:

```bash
python -m pip install --upgrade pip
python -m pip install 'setuptools>=84.1,<85'
python -m pip install -e ./orbit-ai -e './orbit-ai-rag[dev]'
```

Run the same checks used by CI from the `orbit-ai-rag` directory:

```bash
python -m pytest -q
python -m ruff check src tests
python -m ruff format --check src tests
python -m mypy
python -m build
pip-audit --skip-editable --progress-spinner off
```

CI runs this set on Python 3.11, 3.12, 3.13, and 3.14. The audit excludes editable workspace
packages; it checks installed, non-editable dependencies.

## Contracts and compatibility

- Keep public models bounded and validated. Add explicit regression coverage when changing accepted
  values, defaults, limits, or serialization behavior.
- `CharacterChunker` reports half-open Python string offsets. Preserve those semantics when changing
  chunking; offsets refer to Python characters, not encoded byte positions.
- Preserve document and chunk provenance through adapters. Treat source content, prompts, generated
  text, tool results, and provider errors as untrusted data.
- Keep embedding, retrieval, and reranking interfaces provider-neutral. Do not add a storage backend
  or provider SDK here when it belongs in `orbit-vector`, `orbit-search`, or a provider adapter.
- Do not log raw documents, prompts, model responses, credentials, or sensitive provider errors.
- Default tests must be deterministic and local. Provider calls, model downloads, paid APIs, and
  external services need explicit opt-in coverage and documented credentials.

## Releases

The project is pre-alpha. Before proposing a release, review the changelog, build the wheel and
source archive, and inspect their contents. Check dependency bounds and the supported Python matrix.
Public contract changes must include migration notes and follow the compatibility policy in the
architecture guide. Do not describe the package as installable from PyPI until a release is
published and verified there.
