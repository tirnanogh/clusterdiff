# clusterdiff

**Image comparison for visual regression testing that ignores anti-aliasing noise but catches real changes.**

> Status: early development. The outline below is the plan; sections fill in as the code lands.

## The problem

<!-- Thousands of chart screenshots rendered in the same pane. Font smoothing and anti-aliasing
     change from run to run, so exact comparison is flaky, and a global "max N differing pixels"
     budget either lets real regressions through or keeps failing on noise. -->

## The idea: tolerate scattered differences, reject solid ones

<!-- Anti-aliasing differences are thin and scattered. Real changes (moved element, missing bar,
     changed text) form solid blocks. clusterdiff fails only when the differing pixels form a solid
     N×N square or a thin strip, so noise passes and small real changes still fail.
     Diagram + before/after images. -->

## Benchmark

<!-- False positives / missed regressions vs pixelmatch (Playwright's comparator)
     on generated chart images. -->

## Usage

<!-- Python API, CLI, batch mode over folders, HTML report. -->

## Development

The only thing to install is [uv](https://docs.astral.sh/uv/getting-started/installation/).
It fetches the right Python version and the exact locked dependencies into `.venv`:

```sh
uv sync
```

Prefer not to install anything? The repo also ships an optional **devcontainer**
(VS Code *Reopen in Container*, or GitHub Codespaces) with the same toolchain.

| Tool | Role | Why this one |
|---|---|---|
| [uv](https://docs.astral.sh/uv/) | Python versions, virtualenv, dependencies, lockfile, builds | One fast tool instead of pyenv + pip + venv + pip-tools. `uv.lock` makes installs reproducible. |
| [NumPy](https://numpy.org/) | Pixel arrays and colour difference | The colour check runs on every pixel at once. Cluster search has two methods: a plain pixel-by-pixel scan (default, easy to read, fast enough for typical chart sizes) and a fully vectorised summed-area-table version for large or very noisy images. |
| [Pillow](https://python-pillow.github.io/) | Reading and writing PNGs | The standard Python imaging library. Used only for I/O. |
| [ruff](https://docs.astral.sh/ruff/) | Linter, bug rules only | Catches the bug patterns pyright does not: bare `except`, mutable default arguments, loop variables captured in closures, `raise` without `from`. No style rules and a **no `# noqa`** policy, so a failure always means a likely bug. No auto-formatter: Python's indentation is already syntax, and hand alignment is kept on purpose. |
| [pyright](https://microsoft.github.io/pyright/) (strict) | Static type checking | Strict mode from the first line: every function fully typed, no implicit `Any`. Image arrays are typed `NDArray[np.uint8]`. Same engine as VS Code's Pylance, so the editor and CI agree. |
| [pytest](https://docs.pytest.org/) | Tests | Algorithm tests use tiny synthetic arrays written in the test itself, so the tests read as documentation. |
| GitHub Actions | CI | Lint, types and tests on Python 3.12–3.14. |
| Devcontainer (optional) | Zero-install environment | For Codespaces, remote work or a quick try. Day-to-day work happens on a normal machine with one's own tools; reproducibility comes from `uv.lock`, not from the container. |
| [Claude Code](https://docs.claude.com/en/docs/claude-code) | AI pair programmer | Project conventions for it live in [`CLAUDE.md`](CLAUDE.md). |

```sh
uv run pytest           # tests
uv run pyright          # types
uv run ruff check       # lint
```

## License

MIT
