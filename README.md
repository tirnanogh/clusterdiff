# clusterdiff

**Image comparison for visual regression testing of generated images (charts, diagrams, rendered
UIs): it ignores anti-aliasing noise but catches real changes.**

I built the first version years ago at a previous job, and it ran for years. This one is a
rewrite from scratch with Claude Code, measured against other tools on generated charts.
[How it was built](#how-it-was-built) says which choices were mine and which were the AI's.

![One bar 2% taller: the change in red, the rest dimmed](docs/figures/usage_highlight.png)

It excels at slight jitter, text that lands a fraction of a pixel elsewhere at each run. On the
[benchmark](#on-the-benchmark), its connected rule tolerated slight jitter on 47 of 50 charts and
caught every changed value, line, marker and tick label. A pixel budget, RMS or SSIM tuned to
give up as much tolerated 8 at most. Those 8 come from my test charts having little text. On
images with 20 labels or more, the whole-image scores tolerated none, and the connected rule
still 18 to 20 of 20. It [does not depend on how much text](#the-amount-of-text) the chart has.

One limit to know first. A single changed character in small text is about the size of the
jitter, so a setting that tolerates jitter can miss it. If your images must catch that, a
stricter setting catches all of it, and then tolerates about as little as a whole-image score.
[Know its limits](#when-to-use-it) has the numbers. Test it on your own images.

> Status: early. The library, the benchmark and the documentation work. The command line is
> still a stub.

## The problem

A chart drawn as one image is only pixels. Its bars, axes, labels and legend have no elements
inside that a test can target. So the test compares the whole image, and masks the parts that
change on purpose, like a date or a timestamp.

Exact comparison doesn't work, because the rendering isn't consistent. Font smoothing and
anti-aliasing change between runs and between machines. A budget of N differing pixels doesn't
work either. Set it low and it fails on noise. Set it high and it lets real changes through.

## How it started

At a previous job, I ported UI tests from TestComplete to Selenium. TestComplete had an image
comparison built in, with a mask, a tolerance and a pixel budget. Selenium had nothing like it.
I spent a week trying existing tools, ImageMagick included, and none of them fit the job. So I
started rebuilding the TestComplete version by hand, in JavaScript like the rest of the tests,
with no image library.

Tests kept failing on differences nobody could see, and that frustrated me. Depending on the
budget, a comparison failed on noise or let real changes through. While working on that budget
algorithm, I saw that the noise was scattered and the real changes were solid, and I thought of
clusters. In one pass of about two hours, I wrote both methods, the pixel budget and the cluster
rule. From then on I only used the cluster rule.
The strip was 2 px wide, and on the noisiest charts (trends, wafer flows, box plots) I widened
it to 3, chart by chart.
It then ran for years on thousands of statistical charts, about 20 chart types (wafer maps,
histograms, Paretos, trends, distributions) and their variants.

The image comparison was one layer of those tests. Titles and legends were checked as text, and
values through the tooltips. On wafer maps, a die moved a little between runs, so a binary
search found the die to hover. The picture covered the drawing.

I liked that tool. This repo rebuilds it from scratch in Python with Claude Code, to show how I
work. A real problem, a simple algorithm, then a benchmark to challenge every choice. See
[How it was built](#how-it-was-built).

## The idea: tolerate scattered differences, reject solid ones

Anti-aliasing noise is thin and scattered. A real change is solid: a moved element, a missing
bar, changed text. clusterdiff compares each pixel, then fails only if the differing pixels
completely fill a small square (4 x 4 by default) or a thin strip (1 x 8, across or down).
Scattered noise never fills one. A real change almost always does. The exception is a single
changed character in small text, see [know its limits](#when-to-use-it).

![Scattered noise tolerated, a solid block caught](docs/figures/window_rule.png)

In red, the windows that made the comparison fail. In amber, differences that were tolerated.
A second rule, `cluster_rule="connected"`, judges connected groups by their size instead of
their shape. [The options, one by one](docs/options.md) explains every option with figures.

For the curious, this is a morphological erosion of the difference mask, with the square and
the two strips as structuring elements. The images differ if anything survives. I didn't start
from the theory. I got there from the problem, as a single scan that stops at the first full
window.

## When to use it

clusterdiff is for generated images: images drawn by code, with flat colours, sharp edges,
text and thin lines, and not too busy. On those, a real change stands out as a solid block and
rendering noise does not. I built it for statistical charts, about 20 types and their
variants. Wafer maps were the clearest case, each die a cell coloured by its bin or by a
parameter value.

The main case is output that is not consistent. The same chart does not come out the same
twice, so an exact comparison fails at random and the images can't be tested at all. The
guidelines below come from the [comparison](#compared-with) with other tools, on the same
generated images.

**Use it when the output is not consistent:**

- **The rendering noise changes between runs** and you can't pin it: text drawn client-side,
  another machine, another font engine. Tuned to miss nothing, a pixel budget, RMS and SSIM
  tolerated slight text jitter on 2 to 4 charts of 50, and clusterdiff's strictest setting on 4.
  When the text is also checked another way, clusterdiff's connected rule tolerated 47 and still
  caught every line and marker. With heavier jitter, `text_noise` or a wider strip still pass,
  where the whole-image scores pass 2 to 4 of 50.
- **Text anti-aliasing is what breaks your tests.** The fixes I know are a mask or a higher
  threshold. A mask has to cover every label, tick and legend, and follow them when a chart
  changes. I found that heavy to manage. A higher threshold lets real changes through too.
  `text_noise` targets the text instead. It forgives grey changes shaped like text and keeps
  checking the rest. With `shift_tolerance=1`, it tolerated all the text jitter and 20 of 50
  font-engine changes. It still caught every change that was not text. The price is that
  changed text is no longer caught. When I could, I checked the legend and text on their own,
  as elements, and read the values from the tooltips. The image comparison covered the drawing.
- **The whole image can move by a pixel** (a margin, a scrollbar). The shift check forgives
  it and still catches real changes. No whole-image score does.

**It also helps when:**

- **The images vary in size or content.** Its rules are sizes in pixels, so one setting fits
  every image. A whole-image threshold has to be tuned per kind and size of image, with thin
  margins ([image size](benchmark/image_size.md)).
- **You need to see why a comparison failed.** Every differing pixel is either part of a
  cluster, tolerated, or forgiven, and `highlight` draws that.
- **The whole chart is what matters.** Some images have nothing inside to target: a canvas
  chart, a matplotlib figure, a native app, a PDF page rendered as an image. Others have too
  much: an SVG chart where every bar, die and tick is its own element. Checking those one by
  one gets very hard. One image comparison checks the whole chart at once.

**Use something else when:**

- **The output is consistent:** the renderer is pinned and every run gives the same pixels. A
  zero pixel budget or a hash is simpler. On the benchmark, a zero budget caught all 200
  changes and the smallest dies.
- **You only need a few specific elements:** a title, a total, one label. A DOM or text
  assertion is more precise for those. It also works alongside an image comparison.
- **The question is "would a person notice?"** pixelmatch's perceptual distance or an AI tool
  answers that. clusterdiff answers "did the output change?".
- **Photos, textures, gradients, very busy images.** Natural noise forms solid blocks
  everywhere, so the cluster rule has nothing to separate. SSIM or an AI tool is designed for
  those.

**Know its limits:**

- **A single changed character in small text.** One digit changed in a 7 to 11 pt note is
  thin, short strokes, about the size of text jitter. The default missed 26 of these 60 changes,
  and connected 40 px missed 32. Connected 10 px caught all of them, and then tolerated slight
  jitter on 4 charts of 50, like a whole-image score tuned to the images. That is the trade-off
  of the whole approach, and how much it costs depends on your text. If it matters for your
  charts, test both settings on your own images, or check the text as text.
- **Blended edges and thin lines.** No setting tolerates edges blended differently and still
  catches a removed 1 px line, because they have the same shape. Strip 4 tolerated 198 of 200
  anti-aliasing pairs but misses thin lines.
- **Small colour changes.** A change below `color_tolerance` is not seen. On a gradient colour
  scale, lower it (see [choosing the options](#choosing-the-options)).
- **Changed text with `text_noise`.** That option gives up on text on purpose.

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

The results depend on what you value, because not all failures are equal. Missing a changed
value or a moved legend lets a real bug through. Missing one digit in a small note may not
matter if the text is checked another way, and it is the whole point if it isn't. It also
depends on the size of your text. The smaller the text, the closer a changed character gets to
the size of jitter. Connected 40 px missed every single digit changed in 7 pt text, and 6 of 20
at 9 and 11 pt. A false alarm on jitter lets nothing through, but it costs a rerun and some
trust in the tests. So I don't add everything into one score. The tables count each kind of
change and each kind of noise on its own, for you to weigh against your own images. The
benchmark's verdict uses one order. A core change (a value, a legend, a colour) must always be
caught. Missing a thin line, a marker or a text change is a trade-off, and the verdict names it.

The [benchmark](benchmark/results.md) runs the method behind each of these on the same 540
pairs: pixelmatch with Playwright's defaults, a pixel budget (the colour check, then a count, as
ImageMagick's `AE` and Resemble.js do), RMS (pytest-mpl) and SSIM (scikit-image's defaults, as
offered by jest-image-snapshot). For the budget, RMS and SSIM, I picked the loosest threshold
that still catches all 200 changes, after seeing the results. That favours them, because
clusterdiff's settings were not tuned on these pairs. The hardest change to catch decides how
loose each threshold can be, and it is the same one for all three. One digit changed in 7 pt
text changes only 20 pixels, so the budget can allow 19 at most. It scores RMS 0.894 and SSIM
0.999929, hence RMS 0.89 and SSIM 0.99993.

![Changes caught, then noise tolerated per kind, per method](docs/figures/comparison.png)

Noise tolerated per kind, of 50 pairs each:

| Method | Changes caught (of 200) | Text jitter 0.2 px | Text jitter 0.5 px | Sub-pixel shift | Pixel snapping | Font engine |
|---|---|---|---|---|---|---|
| pixelmatch, Playwright defaults | 171 | 11 | 2 | 0 | 0 | 0 |
| Pixel budget, 19 px | 200 | 2 | 2 | 0 | 0 | 0 |
| RMS 0.89 | 200 | 4 | 2 | 0 | 0 | 0 |
| SSIM 0.99993 | 200 | 3 | 2 | 0 | 0 | 0 |
| RMS 2 (pytest-mpl's default) | 142 | 27 | 4 | 0 | 0 | 0 |
| clusterdiff default | 174 | 6 | 2 | 0 | 0 | 0 |
| clusterdiff connected, 10 px, 4 neighbours | 200 | 4 | 2 | 0 | 0 | 0 |
| clusterdiff connected, 40 px, 4 neighbours (misses small text changes) | 168 | 47 | 6 | 0 | 0 | 0 |
| clusterdiff `text_noise`, shift 1 (misses changed text) | 120 | 50 | 50 | 26 | 0 | 20 |
| clusterdiff strip 4 (misses thin lines, 1 marker, text changes) | 105 | 50 | 48 | 50 | 50 | 0 |

When everything must be caught, small text included, there is no winner. A whole-image score
tuned on the images and clusterdiff's strictest setting tolerate about the same noise, a few
charts of slight jitter. The [difficulty report](benchmark/difficulty.md) shows why. At that
strictness, all of them miss the same pairs.

The difference shows when you accept a trade-off. The table below loosens each method until it
misses some small text changes, and keeps every changed value, line and marker caught. Slight
text jitter tolerated, of 50 charts:

| Small text changes caught (of 80) | clusterdiff, connected rule | Best of pixel budget, RMS and SSIM |
|---|---|---|
| 80 | 4 (10 px) | 4 |
| 74 | 13 (20 px) | 4 |
| 60 | 40 (30 px) | 6 |
| 48 to 54 | 47 (40 px) | 8 |

The few charts the whole-image scores tolerate come from my choice of test. My charts have
little text. With more text, every whole-image score drops to zero, at any row of this table.
clusterdiff's strict row does too, but its tolerant rows hold (see [the amount of
text](#the-amount-of-text)).

Three things set them apart:

- **Shape tolerates more.** A whole-image score adds jitter and changes into one number, so
  loosening it gains little. The connected rule judges each group of differences on its own.
  With a known trade-off, clusterdiff goes further still. `text_noise` tolerated every jittered
  chart, heavy jitter included, and strip 4 almost every kind of noise in the table except a
  new font engine. On heavy jitter, the whole-image scores tolerated 2 to 4 of 50.
- **The threshold depends on the image.** The margins are thin. Each threshold sits right at
  the score of that 7 pt digit, and a slightly looser one misses it. A threshold tuned on one
  image size is also wrong on another ([details](benchmark/image_size.md)). RMS and SSIM average
  over the image, so blank space around the same change shrinks their score. With 8 times the
  space, the 66 px tick label change passed RMS 0.89 and SSIM 0.99993, and a bar 2% taller
  passed pytest-mpl's RMS 2. A pixel budget does the reverse and grows with the content. Repeat
  the chart twice, and a budget of 500 that tolerated the jitter of one chart fails it.
  clusterdiff's rules are sizes in pixels (a 4 x 4 square, a 40 px group). Its default and
  connected rule gave the same answer at every size.
- **The amount of text does not matter.** See below.

### The amount of text

A whole-image score adds up the differences. The same jitter on more text gives a higher score,
until it crosses any threshold. The cluster rule judges each spot on its own. On images of 5 to
80 jittered labels ([details](benchmark/text_amount.md)), with slight jitter (0.2 px), strip 3,
connected 40 px and `text_noise` matched 18 to 20 images of 20 at every amount of text. The
pixel budget, RMS and SSIM matched none from 20 labels on. With heavier jitter (0.5 px), the
cluster rules degrade as text grows, each label being one more chance to form a cluster, but
`text_noise` still matched 16 of 20 at 80 labels, and the whole-image scores none at all.

The strict settings are the exception. clusterdiff's default and connected 10 px matched none
from 20 labels on either, like the whole-image scores. Catching every single digit and
tolerating jitter on text-heavy images don't go together, whatever the tool. Only the tolerant
settings keep their answer as the text grows.

![Images that matched, out of 20, as the amount of jittered text grows](docs/figures/text_amount.png)

This is why I built it. Strip 3 is the width I set on my noisiest charts.

One more case is left out of the table, because none of the other methods tries to handle it:
the whole image moved by 1 px (a margin, a scrollbar, another browser). Every pixel with
content changes, so any whole-image score fails. With `shift_tolerance=1`, clusterdiff checks
whether each cluster only moved. Added to the default, to the connected rule or to strip 4, it
tolerated all 50 shifted images, caught the same changes and changed no number in the table.
A real change that comes with a shift still fails: the moved content is forgiven, the changed
content is not. It has a cost with the window rule, which checks every solid window it finds:
on a noisy chart, 400 ms or more instead of 50 to 95 ms. The connected rule checks once per
group, and stays under 50 ms with the shift check ([timing](benchmark/timing.md)).

`text_noise` is the exception, which is why its row includes the shift: redrawn text partly
moves as a block, so the shift check forgives more of it. Without it, `text_noise` tolerated
all the text jitter but none of the sub-pixel shifts or font-engine pairs.

The colour check itself is a plain difference per RGB channel, on purpose. It catches a removed
light grid line and a die that changed bin, which pixelmatch's perceptual distance misses (0 of
20 grid lines and 1 of 10 dies caught). The [options guide](docs/options.md#color_tolerance-default-25)
explains why it holds up.

## Choosing the options

How each option works, what it catches and where it fails, with figures: [docs/options.md](docs/options.md).

No single setting suits every image. Charts with 1-pixel grid lines, pages rendered by different
browsers and icons with small curved shapes each need a different trade-off. The options can
therefore be set per comparison: a test suite can keep a strict setting for most images and
loosen it only where a renderer is known to be noisy.

The rule behind every recommendation below is that **a setting must catch every real change it
is used for.** Tolerating noise comes second. A setting that gives some changes up is a
trade-off, and its row says what it misses. The default catches any change that fills a 4 x 4
square or a 1 x 8 strip, so even a removed 1 px line, and every extra tolerance is opt-in.

The figures come from the [benchmark](benchmark/results.md), 20 generated charts and 30 wafer
maps, with 240 real changes and 300 noise pairs. 200 of the changes are the ones a setting is
judged on. They are chart regressions, removed lines and markers, changed text (60 of them a
single digit in 7 to 11 pt text) and a die that changes bin. The other 40 (very small dies,
small steps on a gradient) depend on the image type and have their own rows.

| Context | Options | Why |
|---|---|---|
| Same renderer every run, no expected noise | the defaults: `Options()` | A 1 px strip catches even a missing grid line. Caught 174 of 200 changes, all but 26 single digits in small text, and tolerated little noise (slight jitter on 6 of 50 charts, nothing else). |
| Every character matters, and the image is the only check of the text | `cluster_rule="connected", min_group_pixels=10, group_diagonals=False` | Caught all 200 changes, every single digit included. Only this and `square=2` did, of all the settings in the [benchmark](benchmark/results.md) and the [option sweep](benchmark/sweep.md). It tolerates about as little as a whole-image score tuned to the images, slight jitter on 4 of 50 charts. |
| Content that can move by a pixel: a line, or the whole image (another browser, a margin, a scrollbar) | add `shift_tolerance=1` to any setting | Content that only moved is forgiven, content that changed is not, so the default 1 px strip still catches a removed grid line. Caught the same changes as without it, and tolerated the whole image moving by 1 px (50 of 50). Cheap with the connected rule, costly with the window rule on noisy images (see the timing below). |
| Text jitter, with the text checked another way or large enough. Also small curved shapes (markers, dots, icons) | `cluster_rule="connected", min_group_pixels=40, group_diagonals=False, shift_tolerance=1` | Judges a change by its size, not its shape, so a ring or a removed marker is caught even though no straight strip fits in it. Tolerated slight text jitter on 47 of 50 charts, against 6 for the default, and caught every changed value, line, marker and tick label. **A trade-off: it missed 32 of 60 single digits in small text**, because a change under 40 px passes. Of the 104 settings in the [option sweep](benchmark/sweep.md), it tolerated the most jitter while still checking text. 30 px or 20 px catch more digits and tolerate less (see the [comparison](#on-the-benchmark)). It tolerates no edge noise. |
| Renderers that blend edges differently (pixel snapping, sub-pixel positions), or coloured text that `text_noise` cannot forgive | `strip_width=4, shift_tolerance=1` | A trade-off: tolerated 198 of 200 jitter, sub-pixel shift and pixel snapping pairs, where no setting that catches every line tolerates any edge noise, **but missed every removed 1 px line (0 of 40), one marker of 10 and most small text changes (54 of 80).** A marker is crossed by its own line, so a removed one leaves a ring with gaps that a 4 px strip may not fit in. Use it only where thin lines and markers cannot regress on their own, or check them another way, as elements when the chart has them. |
| Text whose anti-aliasing changes between runs (a chart drawn client-side, another font engine) and cannot be pinned | `text_noise=True, shift_tolerance=1` | Ignores text: every grey-to-grey change is forgiven, except on a straight run of 16 px or more, so a removed grid line or axis is still caught. Tolerated all the text jitter (100 of 100), heavy jitter included, 26 of 50 sub-pixel shifts and 20 of 50 font-engine changes, and caught every non-text change (120 of 120). **Changed text is not caught**: check the text that matters as text (DOM or OCR). |
| Wafer maps or grids with very small cells (under about 5 px) | `square=2` | A die drawn with its border has only about 3 x 3 pixels of colour, too small for the default 4 x 4 square (0 of 10 caught). A square of 2 caught all 10, and all 200 other changes, small text included. |
| Colours on a gradient scale (parameter maps, heat maps) | `color_tolerance=10` | Neighbouring values have close colours: at 25, only 2 of 30 small steps (3 to 10% of the scale) were caught. At 10, 20 of 30, and 190 of the 200 other changes, more than the default. |
| Noise that looks like dithering or a checkerboard | window rule (the default), or `group_diagonals=False` | Scattered pixels never fill a window. With the connected rule, diagonal neighbours would join them into one big group. |
| Large or very noisy images, no shift tolerance needed | `method="vectorized"` | Same result as the default scan. The cost depends on the image size, not the number of differences. |

The [timing table](benchmark/timing.md) gives the cost of each option on one 640 x 400 chart.
The default takes 8 to 94 ms depending on how many pixels differ, and the connected rule is
the fastest. `text_noise` adds about 10 to 40 ms. `shift_tolerance` is the expensive one:
each cluster gets its own check, so noisy images take 400 ms or more with a shift of 1, unless
it is used with the connected rule (under 50 ms). `matches` stops at the first cluster, so a
chart that fails takes about 7 ms, shift check included (about 45 to 50 ms with `text_noise`).

Two of these settings at work:

![A small die changes bin: missed with square 4, caught with square 2](docs/figures/small_die.png)

![A ring marker removed: missed with strip 3, caught with the connected rule](docs/figures/connected_ring.png)

Two settings deserve care in every context:

- **`color_tolerance`** (default 25, per RGB channel). Anything below it is invisible to every
  other option. A light-grey grid line on white differs by about 38 levels, so a tolerance of 40
  would miss its removal.
- **Text drawn by a different font engine** (hinting on or off, another OS) changes glyph shapes,
  not just their position. No option tolerates that without also missing changed text: keep the
  font rendering fixed between runs when you can. When you cannot, `text_noise=True` gives up
  on text on purpose and keeps checking everything else.

## Usage

Not on PyPI yet. Install from GitHub:

```sh
uv add git+https://github.com/tirnanogh/clusterdiff
```

### Check for regressions

`matches` answers pass or fail, and stops at the first cluster it finds. On a failing chart it
takes about 7 ms ([timing](benchmark/timing.md)).

```python
from clusterdiff.compare import matches
from clusterdiff.image import load_rgb

def test_yield_chart():
    reference = load_rgb("references/yield.png")
    current = load_rgb("output/yield.png")
    assert matches(reference, current)
```

### See what changed

`compare` gives the same answer, and explains every differing pixel. `highlight` draws it: red
for the clusters that failed, amber for the noise that was tolerated, the rest dimmed. I ran
this as a separate step, only on the charts that failed.

```python
from clusterdiff.compare import compare
from clusterdiff.highlight import highlight
from clusterdiff.image import load_rgb, save_rgb

result = compare(reference, current)
save_rgb(highlight(current, result), "output/yield.diff.png")
print(f"{result.cluster_pixels} px in clusters, {result.tolerated_mask.sum()} px tolerated")
# 238 px in clusters, 0 px tolerated
```

That diff image is the one at the top of this page.

### Ignore what changes on purpose

A mask image skips a date, a timestamp or a live value. Black means not compared.

```python
from clusterdiff.image import load_mask

ignore = load_mask("references/yield.mask.png")
assert matches(reference, current, ignore=ignore)
```

### Charts whose text moves between runs

The case that made me write this tool. A chart drawn in the browser lands its text a fraction
of a pixel elsewhere at each load. `text_noise` forgives that, and keeps checking lines and
colours.

```python
from clusterdiff.compare import Options

CLIENT_SIDE = Options(text_noise=True, shift_tolerance=1)
assert matches(reference, current, CLIENT_SIDE)
```

![Tick label redrawn 0.5 px away: a false alarm by default, tolerated by text_noise](docs/figures/text_noise_jitter.png)

The price is that changed text is not caught either. Check the text that matters on its own, as
text.

### Markers, dots and other small shapes

The connected rule judges a change by its size, not its shape, so a removed marker fails even
when no straight strip fits in it.

```python
MARKERS = Options(cluster_rule="connected", min_group_pixels=40, group_diagonals=False)
assert matches(reference, current, MARKERS)
```

At 40 px it also tolerates most text jitter, and a change under 40 px passes, a single digit in
small text included. Lower `min_group_pixels` if your smallest change that matters is smaller.

[Choosing the options](#choosing-the-options) says which settings fit which images, and
[the options, one by one](docs/options.md) shows each of them at work.

## How it was built

The base of the tool is my algorithm. I wrote it in a couple of hours, and it then ran for
years on thousands of charts. It is a colour check per channel, then each differing pixel
checked as the corner of a square and two strips, stopping at the first one that is full. The
default scan in this version is still that algorithm.

For this version, I set the direction and Claude Code wrote most of the code. The newer options
started as my ideas. They forgive a cluster that only moved, judge a change by its number of
pixels instead of its shape, choose whether diagonal neighbours belong to the same group, and
ignore text noise while keeping lines. Claude Code turned them into algorithms, built the
benchmark and the option sweep, drew the figures, and proposed ideas of its own, like the
vectorized search.

My part was the loop around that work. I steered the benchmark, the test suite that judges
every option. I analysed each result myself, or challenged Claude's reading of it. I found the
problems and provided the solutions, then ran the loop again.

The most important part was understanding the data. When a number looked wrong, or too good,
the question was why. Was it a bias in the tests, a bug in the algorithm, or a gap in what it
handles? Each answer called for a different fix. A biased test gets rebalanced, a bug gets
fixed, a gap gets a new option or a documented limit. Finding the missing tests was shared.
Some came from me, some from Claude. One of them, a single digit changed in small text,
changed the headline of this page. These are the choices that came out of it.

- **The simple colour check stayed.** Claude described pixelmatch's perceptual distance. I
  asked which was better, and the benchmark answered. The plain check catches a removed grid
  line and a die that changed bin, where pixelmatch misses most of them.
- **A readable scan by default.** Claude proposed a vectorized search with a summed-area table.
  It stays as an option, but the default is the plain loop over differing pixels, which anyone
  can follow and which is fast enough for charts.
- **One option for text.** I asked for the best single option for text noise, with lines that
  are clearly not text protected. We tried several (a separate grey tolerance from Claude, my
  idea of matching neighbouring grey pixels). Measured, `text_noise` with its line guard beat
  them, and the others were dropped.
- **A stricter default.** The benchmark showed that my 2 px strip misses every removed 1 px
  line. The default is now 1, and wider strips are documented trade-offs.
- **Trade-offs are allowed, if nothing does better.** A setting that misses thin lines can still
  be the right choice, for noise nothing else tolerates. But it is only listed if no setting
  that catches more tolerates as much.
- **A fair comparison.** The whole image moved by 1 px is left out of the comparison table,
  because none of the other tools tries to handle it. It has its own paragraph.
- **Fail fast, explain later.** As in my original, `matches` stops at the first cluster. The diff
  image is a separate step.
- **Tests built from real failures.** The first benchmark had generic charts. I added what broke
  in production, wafer maps and text that lands elsewhere at each page load.
- **Results per category, then per difficulty.** A single total hides what each method is good
  and bad at. I insisted, more than once, on splitting the results by kind of change and kind
  of noise. Then I had the idea of rating the difficulty of every test. Split by category, the
  tables show each method's strengths and weaknesses. Rated by difficulty, they show that at
  equal strictness, every method misses the same changes. So the comparison now holds the
  trade-off equal.
- **A trade-off shown plainly.** Single digits changed in small text showed that the setting
  with the best numbers misses some of them. I asked for a test that says it outright (a 39 px
  change passes with 40 px groups), and the limit is stated at the top of this page.
- **The axes the benchmark didn't show.** I thought about what the benchmark held fixed, like
  the amount of text, the size of the image and the number of changes. Each got its own test.
  The few jittered charts the other methods tolerated came from my charts having little text,
  and on text-heavy images they tolerated none. A threshold tuned at one image size missed
  changes at another. clusterdiff's tolerant settings held on both. The README now says so next
  to the numbers, and opens the benchmark by saying the results depend on what you value.
- **Results challenged, not trusted.** When the comparison table credited the shift check for
  noise it did not change, I questioned it, and it was measured again and fixed. Every number in
  this README was measured or counted, and claims I could not back were cut.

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
| [NumPy](https://numpy.org/) | Pixel arrays and colour difference | The colour check runs on every pixel at once. Cluster search has two methods: a plain pixel-by-pixel scan (default, easy to read, fast enough for typical chart sizes) and a fully vectorized summed-area-table version for large or very noisy images. |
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
