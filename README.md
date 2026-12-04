# clusterdiff

**Image comparison for visual regression testing of generated images (charts, diagrams, rendered
UIs): it ignores anti-aliasing noise but catches real changes.**

> Status: early development. The outline below is the plan, and sections fill in as the code lands.

## The problem

<!-- Many images have no structure a test tool can target: a chart drawn as one single image is
     only pixels (bars, axes, labels, legend), with no elements inside. So the whole image has to
     be compared, and the parts to skip (a date, a timestamp) can only be masked by pixel region,
     with an ignore-mask image.
     Then font smoothing and anti-aliasing change from run to run and from machine to machine, so
     exact comparison is flaky, and a global "max N differing pixels" budget either lets real
     regressions through or keeps failing on noise. -->

## How it started

<!-- In my voice. A previous job: porting UI tests from TestComplete to Selenium. TestComplete had
     an image compare API (mask, tolerance, pixel budget). Selenium had nothing equivalent.
     After a week trying existing tools (ImageMagick, built for photos), I wrote my own in a
     couple of hours: first a pixel budget, which failed on noise or let changes through. Then,
     by testing, the cluster rule. It ran for years on thousands of statistical charts: wafer
     maps and about 20 other chart types, each with its own options.
     The image comparison was one layer: titles and legends were checked as text, values through
     the tooltips (on wafer maps, a binary search found each die to hover, as its position
     shifted a little between runs), and the picture covered the drawing.
     This repo: recreate with Claude Code something I built long ago and liked, and show the
     approach: a real problem solved with an algorithm, then a benchmark to challenge each
     choice. Link to "How it was built" (my decisions vs AI proposals). -->

## The idea: tolerate scattered differences, reject solid ones

<!-- Anti-aliasing differences are thin and scattered. Real changes (moved element, missing bar,
     changed text) form solid blocks. clusterdiff fails only when the differing pixels form a solid
     N×N square or a thin strip, so noise passes and small real changes still fail.
     Diagram + before/after images.
     Link to theory: this is morphological erosion of the difference mask with three structuring
     elements (the square and the two strips). The images differ if anything survives. The
     cluster mask, the union of all full windows, is the morphological opening. The original
     was arrived at from the problem itself, as a single scan with early exit. -->

## When to use it

clusterdiff is for generated images: images drawn by code, with flat colours, sharp edges,
text and thin lines, and not too busy. On those, a real change stands out as a solid block and
rendering noise does not. I built it for statistical charts (about 20 types, each with its own
options) and wafer maps, where each die is a cell coloured by its bin or by a parameter value.

The main case is output that is not consistent. The same chart does not come out the same
twice, so an exact comparison fails at random and the images can't be tested at all. The
guidelines below come from the [comparison](#compared-with) with other tools, on the same
generated images.

**Use it when the output is not consistent:**

- **The rendering noise changes between runs** and you can't pin it: text drawn client-side,
  another machine, another font engine. A pixel budget, RMS and SSIM catch all 140 changes once
  their threshold is tuned, and then tolerate 6 to 10 of 200 anti-aliasing pairs. clusterdiff's
  connected rule catches them all too, and tolerated 55.
- **Text anti-aliasing is what breaks your tests.** The fixes I know are a mask or a higher
  threshold. A mask has to cover every label, tick and legend, and follow them when a chart
  changes. I found that heavy to manage. A higher threshold lets real changes through too.
  `text_noise` targets the text instead. It forgives grey changes shaped like text and keeps
  checking the rest. With `shift_tolerance=1`, it tolerated all the text jitter and 34 of 50
  font-engine changes. It still caught every change that was not text. The price is that
  changed text is no longer caught. When I could, I checked the legend and text on their own,
  as elements, and read the values from the tooltips. The image comparison covered the drawing.
- **The whole image can move by a pixel** (a margin, a scrollbar). The shift check forgives
  it and still catches real changes. No whole-image score does.

**It also helps when:**

- **The images vary in size or content.** Its rules are sizes in pixels, so one setting fits
  every image. A whole-image threshold has to be tuned per kind of image, with thin margins.
- **You need to see why a comparison failed.** Every differing pixel is either part of a
  cluster, tolerated, or forgiven, and `highlight` draws that.
- **The whole chart is what matters.** Some images have nothing inside to target: a canvas
  chart, a matplotlib figure, a native app, a PDF page rendered as an image. Others have too
  much: an SVG chart where every bar, die and tick is its own element. Checking those one by
  one gets very hard. One image comparison checks the whole chart at once.

**Use something else when:**

- **The output is consistent:** the renderer is pinned and every run gives the same pixels. A
  zero pixel budget or a hash is simpler. On the benchmark, a zero budget caught every change, the smallest dies
  included.
- **You only need a few specific elements:** a title, a total, one label. A DOM or text
  assertion is more precise for those. It also works alongside an image comparison.
- **The question is "would a person notice?"** pixelmatch's perceptual distance or an AI tool
  answers that. clusterdiff answers "did the output change?".
- **Photos, textures, gradients, very busy images.** Natural noise forms solid blocks
  everywhere, so the cluster rule has nothing to separate. SSIM or an AI tool is designed for
  those.

**Know its limits:**

- **Blended edges and thin lines.** No setting tolerates edges blended differently and still
  catches a removed 1 px line, because they have the same shape. Strip 4 tolerates every
  anti-aliasing pair but misses thin lines.
- **Small colour changes.** A change below `color_tolerance` is not seen. On a gradient colour
  scale, lower it (see [choosing the options](#choosing-the-options)).
- **Changed text with `text_noise`.** That option gives up on text on purpose.

## Benchmark

<!-- False positives / missed regressions vs pixelmatch (Playwright's comparator)
     on generated chart images. -->

## Compared with

Most tools reduce a comparison to one number for the whole image (pixels past a tolerance,
RMS, SSIM) and fail past a threshold. clusterdiff decides on the shape of the differences
instead. It complements these tools more than it replaces them: it can compare the screenshots
they take.

| Tool | How it decides | What it does that clusterdiff doesn't |
|---|---|---|
| Playwright `toHaveScreenshot` ([pixelmatch](https://github.com/mapbox/pixelmatch)) | Perceptual colour distance per pixel (YIQ, `threshold=0.2`), anti-aliasing detection, then a pixel budget for the whole image (`maxDiffPixels`, 0 by default) | Takes the screenshots, masks by element locator, manages the baselines |
| jest-image-snapshot | pixelmatch or SSIM, then a budget in pixels or percent | Optional blur before comparing, Jest's snapshot workflow |
| pytest-mpl | RMS of the channel differences (tolerance 2 by default), or a hash | Renders matplotlib figures straight from tests, manages baselines, HTML summary |
| Resemble.js, BackstopJS | Per-channel tolerance, optional anti-aliasing and colour ignoring, then a mismatch percentage | Scenario-based web testing with visual reports |
| ImageMagick `compare` | One metric per image: AE with `-fuzz`, RMSE, SSIM and more | Any image format, a CLI everywhere, many metrics |
| AI visual tools (such as Applitools Eyes) | Trained models, with match levels such as layout only | Accepts content or layout changes a person would accept, hosted review dashboard |

### On the benchmark

The [benchmark](benchmark/results.md) runs the method behind each of these on the same 480
pairs: pixelmatch with Playwright's defaults, a pixel budget (the colour check, then a count, as
ImageMagick's `AE` and Resemble.js do), RMS (pytest-mpl) and SSIM (scikit-image's defaults, as
offered by jest-image-snapshot). For the budget, RMS and SSIM, I picked the loosest threshold
that still catches all 140 changes, after seeing the results. That favours them: clusterdiff's
settings were not tuned on these pairs.

| Method | Changes caught (of 140) | Anti-aliasing tolerated (of 200) | Font engine (of 50) |
|---|---|---|---|
| pixelmatch, Playwright defaults | 111 | 13 | 0 |
| Pixel budget, 65 px | 140 | 6 | 0 |
| RMS 2 (pytest-mpl's default) | 120 | 35 | 0 |
| RMS 1.3 | 140 | 10 | 0 |
| SSIM 0.9998 | 140 | 8 | 0 |
| clusterdiff default | 140 | 12 | 0 |
| clusterdiff connected, 40 px, 4 neighbours | 140 | 55 | 0 |
| clusterdiff `text_noise`, shift 1 (misses changed text) | 120 | 126 | 34 |
| clusterdiff strip 4 (misses thin lines, 1 marker) | 99 | 200 | 0 |

With a threshold tuned on the images, a whole-image score catches everything and tolerates
about as little noise as clusterdiff's default. Two things set them apart:

- **The threshold depends on the image.** The margins are thin: SSIM 0.9998 fails, and a die
  that changed bin scores up to 0.99973. RMS also shrinks with image size: the same 66 px text
  change scores 2.25 on these 640 x 400 charts, and half that on an image four times larger.
  clusterdiff's rules are sizes in pixels (a 4 x 4 square, a 40 px group), the same on any image.
- **Shape tolerates more.** Judging the shape of the differences, clusterdiff tolerated 55 of
  200 anti-aliasing pairs while still catching every change. With a known trade-off, it goes
  much further: all 200 anti-aliasing pairs when thin lines and markers do not matter.

One more case is left out of the table, because none of the other methods tries to handle it:
the whole image moved by 1 px (a margin, a scrollbar, another browser). Every pixel with
content changes, so any whole-image score fails. With `shift_tolerance=1`, clusterdiff checks
whether each cluster only moved. Added to the default, to the connected rule or to strip 4, it
tolerated all 50 shifted images, caught the same changes and changed no number in the table.
A real change that comes with a shift still fails: the moved content is forgiven, the changed
content is not. It has a cost with the window rule, which checks every solid window it finds:
on a noisy chart, 400 ms or more instead of 50 to 90 ms. The connected rule checks once per
group, and stays under 40 ms with the shift check ([timing](benchmark/timing.md)).

`text_noise` is the exception, which is why its row includes the shift: redrawn text partly
moves as a block, so the shift check forgives more of it. Without it, `text_noise` tolerated
100 of 200 anti-aliasing pairs and none of the font-engine pairs.

### A simple colour check is enough

The colour check is deliberately simple: a pixel differs if any RGB channel moved by more than
`color_tolerance` (25). It uses no colour space and no perceptual weighting. Tolerating noise is
the cluster rule's job, so the colour check can stay strict and predictable. This check ran
unchanged for years in production, and the [benchmark](benchmark/results.md) shows why it holds
up on generated images:

| Real change | Largest channel change | pixelmatch, default threshold, zero budget | clusterdiff default |
|---|---|---|---|
| Light grey grid line removed | 38 | 0 pixels differ: 0/20 caught | 20/20 caught |
| One wafer die changes bin (e.g. green to blue) | up to 136 | 0 pixels differ on 9 of 10 wafers: 1/10 caught | 10/10 caught |

A perceptual distance answers "would a person notice?". It weighs brightness most and colour
least: at `threshold=0.2`, a pure brightness change must exceed about 53 levels to count, and
bin 1 green (`#2ca02c`) to bin 3 blue (`#1f77b4`) stays under the cutoff. A regression test asks
"did the output change?", and the plain per-channel check answers that.

The cost of simplicity: RGB is not perceptually even. On a gradient colour scale (viridis), a
tolerance of 25 sees a value change only once it moves 4 to 11% along the scale, depending on
where it sits. For gradient images, lower `color_tolerance`: on the benchmark's parameter maps
(steps of 3 to 10% of the scale), it catches 20 of 30 at 10, against 2 of 30 at 25.

## Choosing the options

How each option works, what it catches and where it fails, with figures: [docs/options.md](docs/options.md).

No single setting suits every image. Charts with 1-pixel grid lines, pages rendered by different
browsers and icons with small curved shapes each need a different trade-off. The options can
therefore be set per comparison: a test suite can keep a strict setting for most images and
loosen it only where a renderer is known to be noisy.

The rule behind every recommendation below: **a setting is only usable if it catches every real
change.** Tolerating noise comes second. The defaults follow that rule: `Options()` catches every
change above `color_tolerance`, even 1 pixel thick, and every extra tolerance is opt-in.

The figures come from the [benchmark](benchmark/results.md): 20 generated charts and 30 wafer
maps, with 180 real changes and 300 noise pairs. 140 of the changes (chart regressions, removed
lines and markers, changed text, a die that changes bin) are caught by the recommended settings.
Two rows give some of them up on purpose, for noise that nothing else tolerates, and say what
they miss. The other 40 changes (very small dies, small steps on a gradient) depend on the image
type and have their own rows.

| Context | Options | Why |
|---|---|---|
| Same renderer every run, no expected noise | the defaults: `Options()` | Strictest setting: a 1 px strip catches even a missing grid line. Caught all 140 changes, but tolerated almost no noise (12 of 300 pairs). |
| Charts with thin lines that matter, rendered with small shifts | `shift_tolerance=1` | The default 1 px strip still catches a missing grid line, and the shift check forgives a line that only moved by 1 px. Caught all 140 changes and tolerated the whole image moving by 1 px (50 of 50). |
| Small curved shapes (markers, dots, icons), or the most noise tolerated without giving anything up | `cluster_rule="connected", min_group_pixels=40, group_diagonals=False, shift_tolerance=1` | Judges a change by its size, not its shape, so a ring or a removed marker is caught even though no straight strip fits in it. Caught all 140 changes and, of the 96 settings in the [option sweep](benchmark/sweep.md), tolerated the most anti-aliasing noise while doing so (55 of 200 pairs, all of them small text jitter, against 12 for the default). Unlike `text_noise`, it still catches changed text. Lower `min_group_pixels` if a change that matters can be smaller than 40 pixels. |
| Same image could shift by a pixel (a different browser, a margin or a scrollbar) | add `shift_tolerance=1` to any setting | Content that moved as a whole is forgiven, content that changed is not. |
| Renderers that blend edges differently (pixel snapping, sub-pixel positions), or coloured text that `text_noise` cannot forgive | `strip_width=4, shift_tolerance=1` | A trade-off: tolerated all 200 anti-aliasing pairs, against 55 at best for a setting that catches everything, **but missed every removed 1 px line (0 of 40) and one marker of 10.** A marker is crossed by its own line, so a removed one leaves a ring with gaps that a 4 px strip may not fit in. Use it only where thin lines and markers cannot regress on their own, or mask them. |
| Text whose anti-aliasing changes between runs (a chart drawn client-side, another font engine) and cannot be pinned | `text_noise=True, shift_tolerance=1` | Ignores text: every grey-to-grey change is forgiven, except on a straight run of 16 px or more, so a removed grid line or axis is still caught. Tolerated all the text jitter (100 of 100), 126 of 200 anti-aliasing pairs in all and 34 of 50 font-engine changes, and caught every non-text change (120 of 120). **Changed text is not caught**: mask the text that must be checked. |
| Wafer maps or grids with very small cells (under about 5 px) | `square=2` | A die drawn with its border has only about 3 x 3 pixels of colour, too small for the default 4 x 4 square (0 of 10 caught). A square of 2 caught all 10 and still caught all 140 changes. |
| Colours on a gradient scale (parameter maps, heat maps) | `color_tolerance=10` | Neighbouring values have close colours: at 25, only 2 of 30 small steps (3 to 10% of the scale) were caught. At 10, 20 of 30, and still all 140 changes. |
| Noise that looks like dithering or a checkerboard | window rule (the default), or `group_diagonals=False` | Scattered pixels never fill a window. With the connected rule, diagonal neighbours would join them into one big group. |
| Large or very noisy images, no shift tolerance needed | `method="vectorized"` | Same result as the default scan. The cost depends on the image size, not the number of differences. |

The [timing table](benchmark/timing.md) gives the cost of each option on one 640 x 400 chart.
The default takes 8 to 86 ms depending on how many pixels differ, and the connected rule is
the fastest. `text_noise` adds about 20 to 35 ms. `shift_tolerance` is the expensive one:
each cluster gets its own check, so noisy images take 400 ms or more with a shift of 1, unless
it is used with the connected rule (40 ms at most).

Two settings deserve care in every context:

- **`color_tolerance`** (default 25, per RGB channel). Anything below it is invisible to every
  other option. A light-grey grid line on white differs by about 38 levels, so a tolerance of 40
  would miss its removal.
- **Text drawn by a different font engine** (hinting on or off, another OS) changes glyph shapes,
  not just their position. No option tolerates that without also missing changed text: keep the
  font rendering fixed between runs when you can. When you cannot, `text_noise=True` gives up
  on text on purpose and keeps checking everything else.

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
| [uv](https://docs.astral.sh/uv/) | Python versions, virtualenv, dependencies, lockfile, builds | One fast tool instead of pyenv + pip + venv + pip-tools. Dependencies are declared, readable, in `pyproject.toml`. As a library, users get versions from those ranges, so the lock file stays local and CI tests what users get. |
| [NumPy](https://numpy.org/) | Pixel arrays and colour difference | The colour check runs on every pixel at once. Cluster search has two methods: a plain pixel-by-pixel scan (default, easy to read, fast enough for typical chart sizes) and a fully vectorised summed-area-table version for large or very noisy images. |
| [Pillow](https://python-pillow.github.io/) | Reading and writing PNGs | The standard Python imaging library. Used only for I/O. |
| [ruff](https://docs.astral.sh/ruff/) | Linter, bug rules only | Catches the bug patterns pyright does not: bare `except`, mutable default arguments, loop variables captured in closures, `raise` without `from`. No style rules and a **no `# noqa`** policy, so a failure always means a likely bug. No auto-formatter: Python's indentation is already syntax, and hand alignment is kept on purpose. |
| [pyright](https://microsoft.github.io/pyright/) (strict) | Static type checking | Strict mode from the first line: every function fully typed, no implicit `Any`. Image arrays are typed `NDArray[np.uint8]`. Same engine as VS Code's Pylance, so the editor and CI agree. |
| [pytest](https://docs.pytest.org/) | Tests | Algorithm tests use tiny synthetic arrays written in the test itself, so the tests read as documentation. |
| GitHub Actions | CI | Lint, types and tests on Python 3.12 to 3.14. |
| Devcontainer (optional) | Zero-install environment | For Codespaces, remote work or a quick try. Day-to-day work happens on a normal machine with one's own tools. The toolchain is declared in `pyproject.toml` and `.python-version`, not in the container. |
| [Claude Code](https://docs.claude.com/en/docs/claude-code) | AI pair programmer | Project conventions for it live in [`CLAUDE.md`](CLAUDE.md). |

```sh
uv run pytest           # tests
uv run pyright          # types
uv run ruff check       # lint
```

## License

MIT
