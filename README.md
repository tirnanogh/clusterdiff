# clusterdiff

**Image comparison for visual regression testing that ignores anti-aliasing noise but catches real changes.**

> Status: early development. The outline below is the plan; sections fill in as the code lands.

## The problem

<!-- Many images have no structure a test tool can target: a chart drawn as one single image is
     only pixels (bars, axes, labels, legend), with no elements inside. So the whole image has to
     be compared, and the parts to skip (a date, a timestamp) can only be masked by pixel region,
     with an ignore-mask image.
     Then font smoothing and anti-aliasing change from run to run and from machine to machine, so
     exact comparison is flaky, and a global "max N differing pixels" budget either lets real
     regressions through or keeps failing on noise. -->

## The idea: tolerate scattered differences, reject solid ones

<!-- Anti-aliasing differences are thin and scattered. Real changes (moved element, missing bar,
     changed text) form solid blocks. clusterdiff fails only when the differing pixels form a solid
     N×N square or a thin strip, so noise passes and small real changes still fail.
     Diagram + before/after images.
     Link to theory: this is morphological erosion of the difference mask with three structuring
     elements (the square and the two strips); the images differ if anything survives. The
     cluster mask, the union of all full windows, is the morphological opening. The original
     was arrived at from the problem itself, as a single scan with early exit. -->

## When to use it

<!-- Common thread: images with nothing inside to target, compared across runs or machines whose
     rendering noise varies.
     - Canvas-based charts in web apps (Chart.js, ECharts, Plotly in WebGL mode): a <canvas> has
       no DOM inside.
     - Server-side or library plots: matplotlib / seaborn figures, reports rendered to PNG; a
       plotting library's own tests.
     - Cross-machine screenshot tests: the same page on a dev laptop and in CI differs in font
       hinting and anti-aliasing. clusterdiff compares screenshots taken by any tool.
     - Native and desktop apps (Qt, Swing, games): no DOM at all.
     - Rendered documents and maps: PDF pages as images, map tiles.

     When it is not the right tool:
     - The parts can be checked as elements: DOM or text assertions are more precise.
     - Every pixel must match: a zero pixel budget or a hash is simpler.
     - Rendering noise cannot be avoided and every 1-pixel line matters: the default catches
       those lines, but then fails on blended edges too; no setting does both.
     - A colour drifts slightly but stays within color_tolerance: not seen as a difference. -->

## Benchmark

<!-- False positives / missed regressions vs pixelmatch (Playwright's comparator)
     on generated chart images. -->

## Compared with

<!-- Short and factual, no knocking:
     - Playwright toHaveScreenshot: pixelmatch with a per-pixel threshold and a global
       maxDiffPixels / maxDiffPixelRatio budget; masks need element locators.
     - pytest-mpl: a single RMS tolerance over the whole image.
     clusterdiff complements them: it can compare the screenshots those tools take. -->

## Choosing the options

No single setting suits every image. Charts with 1-pixel grid lines, pages rendered by different
browsers and icons with small curved shapes each need a different trade-off. The options can
therefore be set per comparison: a test suite can keep a strict setting for most images and
loosen it only where a renderer is known to be noisy.

The rule behind every recommendation below: **a setting is only usable if it catches every real
change.** Tolerating noise comes second. The defaults follow that rule: `Options()` catches every
change above `color_tolerance`, even 1 pixel thick, and every extra tolerance is opt-in. The figures come from the [benchmark](benchmark/results.md)
(20 generated charts, 110 real changes, 80 noise variants).

| Context | Options | Why |
|---|---|---|
| Same renderer every run, no expected noise | the defaults: `Options()` | Strictest setting: a 1 px strip catches even a missing grid line. Caught all 110 changes; tolerates none of the noise variants. |
| Charts with thin lines that matter, rendered with small shifts | `shift_tolerance=1` | The default 1 px strip still catches a missing grid line; the shift check forgives a line that only moved by 1 px. Caught all 110 changes and tolerated the whole image moving by 1 px. |
| Small curved shapes: markers, dots, icons | `cluster_rule="connected", min_group_pixels=20, shift_tolerance=1` | Judges a change by its size, not its shape, so a ring or a removed marker is caught even though no straight strip fits in it. Also caught all 110 changes. |
| Same image could shift by a pixel (a different browser, a margin or a scrollbar) | add `shift_tolerance=1` to any setting | Content that moved as a whole is forgiven; content that changed is not. |
| Renderers that blend edges differently (pixel snapping, sub-pixel positions) | `strip_width=3, shift_tolerance=1` | Tolerates edges blended over two pixels (56 of the 80 noise variants passed), **but misses faint 1 px lines and some small markers.** Use it only where those cannot regress, or mask them. |
| Noise that looks like dithering or a checkerboard | window rule (the default), or `group_diagonals=False` | Scattered pixels never fill a window. With the connected rule, diagonal neighbours would join them into one big group. |
| Large or very noisy images, no shift tolerance needed | `method="vectorized"` | Same result as the default scan; the cost depends on the image size, not the number of differences. |

Two settings deserve care in every context:

- **`color_tolerance`** (default 25, per RGB channel). Anything below it is invisible to every
  other option. A light-grey grid line on white differs by about 36 levels, so a tolerance of 40
  would miss its removal.
- **Text drawn by a different font engine** (hinting on or off, another OS) changes glyph shapes,
  not just their position. No option tolerates that without also missing changed text. Keep the
  font rendering fixed between runs, or mask text that is expected to change.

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
| [uv](https://docs.astral.sh/uv/) | Python versions, virtualenv, dependencies, lockfile, builds | One fast tool instead of pyenv + pip + venv + pip-tools. Dependencies are declared, readable, in `pyproject.toml`; as a library, users get versions from those ranges, so the lock file stays local and CI tests what users get. |
| [NumPy](https://numpy.org/) | Pixel arrays and colour difference | The colour check runs on every pixel at once. Cluster search has two methods: a plain pixel-by-pixel scan (default, easy to read, fast enough for typical chart sizes) and a fully vectorised summed-area-table version for large or very noisy images. |
| [Pillow](https://python-pillow.github.io/) | Reading and writing PNGs | The standard Python imaging library. Used only for I/O. |
| [ruff](https://docs.astral.sh/ruff/) | Linter, bug rules only | Catches the bug patterns pyright does not: bare `except`, mutable default arguments, loop variables captured in closures, `raise` without `from`. No style rules and a **no `# noqa`** policy, so a failure always means a likely bug. No auto-formatter: Python's indentation is already syntax, and hand alignment is kept on purpose. |
| [pyright](https://microsoft.github.io/pyright/) (strict) | Static type checking | Strict mode from the first line: every function fully typed, no implicit `Any`. Image arrays are typed `NDArray[np.uint8]`. Same engine as VS Code's Pylance, so the editor and CI agree. |
| [pytest](https://docs.pytest.org/) | Tests | Algorithm tests use tiny synthetic arrays written in the test itself, so the tests read as documentation. |
| GitHub Actions | CI | Lint, types and tests on Python 3.12–3.14. |
| Devcontainer (optional) | Zero-install environment | For Codespaces, remote work or a quick try. Day-to-day work happens on a normal machine with one's own tools; the toolchain is declared in `pyproject.toml` and `.python-version`, not in the container. |
| [Claude Code](https://docs.claude.com/en/docs/claude-code) | AI pair programmer | Project conventions for it live in [`CLAUDE.md`](CLAUDE.md). |

```sh
uv run pytest           # tests
uv run pyright          # types
uv run ruff check       # lint
```

## License

MIT
