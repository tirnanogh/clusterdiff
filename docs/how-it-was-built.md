# How it was built, all the choices

The README keeps the main ones. This is the full list of choices that came out of
working with Claude Code on this version, mine and the AI's.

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

