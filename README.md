# BM 32270 and the Babylonian diary of 367 BCE

*A proposed date for a previously undated fragment of the Babylonian Astronomical Diaries*

[BM 32270](https://www.ebl.lmu.de/library/BM.32270) preserves the numbers of five successive nights, from the 21st to the 25th. The month and year are missing. Hermann Hunger published the fragment in 2022 among the *Undated Diaries*. The [CDLI catalogue](https://cdli.earth/P556819) tentatively dates the clay to 323–63 BCE. A later scribe could have copied earlier observations.

**The observations on the last three nights point to a month that began at sunset on 15 September 367 BCE.** A second fragment in the British Museum may preserve the end of a sentence that breaks off on the first.

Special thanks to [L. Carrit Delgado Pinheiro, Y.-S. Ting, J. Clindaniel, L. Li, Y. Liang and N. Shroff](https://arxiv.org/abs/2610.34297) for laying the groundwork for this analysis. The calendar in their [published dataset](https://github.com/tingyuansen/Babylonian_Dating/tree/8e06f1d744fbe00490ba3b041f42ef169fbe564a) supplied the 8,670 lunar months tested here.

## Three nights in Babylon

On the evening of the 23rd, Venus appeared below a star in Ophiuchus. Before dawn on the 24th, the Moon was west of a star in Virgo. A day later it was west of Mars.

Allowing one day on either side of each month’s start gives 26,010 possible first evenings. Under the initial distance limits, the [calendar search](results/search.csv) leaves one evening that fits all three observations. A search of every evening over the same seven centuries and a [separate calculation with Astronomy Engine](analysis/README.md) both return the same date.

![Dates left after each comparison. The calendar search narrows from 26,010 to 65, then 17, then one.](figures/search.svg)

## Why 570 BCE remains possible

The measurement after “Mars” is broken. With [wider limits](results/candidates.csv) and the observations placed 45 minutes from sunset or sunrise, four years remain. In 36 BCE the Sun rose before Mercury on the 21st. In 589 BCE Mercury rose only nine minutes before sunrise. That leaves two more plausible mornings, 203 years apart.

![The Moon lay 4.79° west of Mars in 367 BCE and 13.86° west in 570 BCE.](figures/mars.svg)

The distances written in [twelve other entries](data/mars_examples.tsv) correspond to 1.33° to 5.33° west of Mars. The 367 BCE position falls inside that range. Twelve examples give little basis for ruling out a larger distance altogether. A separate comparison of six tentative readings earlier in the month favors 570 BCE.

## The missing star

The entry for the 21st breaks off after “Mercury.” The next line starts with **2½ cubits**, about five degrees. If that distance belongs to Mercury, which star was about five degrees away?

On 6 October 367 BCE, [Spica was 4.15° from Mercury](results/mercury.csv). The next closest of the 32 reference stars was 12.51° away. Spica also fits the earlier year.

![The positions point to Spica in both years. The separation in 570 BCE was 3.89°.](figures/mercury.svg)

An inscription on the edge of [another diary](http://oracc.org/adsd/adart1/X103661) dates its last month to the sixth month of the 38th year of Artaxerxes II. That places it in the same month as the proposed date for BM 32270.

## Where the line ends

The editors identify [Spica five times](data/spica_lines.tsv) in this diary, including one partial restoration. Only one occurrence ends a line. On the back of [BM 32252](https://www.ebl.lmu.de/library/BM.32252), a shallow groove separates two columns. Spica sits near the left edge of the fragment, at the right end of line 9′ in column IV. The writing farther right belongs to column III and records earlier observations.

If line 6′ on BM 32270 lay opposite that line, the reader would move from Mercury across the break to Spica and return to the left margin of column IV. There, line 7′ on BM 32270 begins with “2½ cubits.”

![The arrows trace a possible reading within column IV from Mercury on BM 32270 to Spica on BM 32252, then back to the left for 2½ cubits. Gray marks the separate column III. The gap is enlarged.](figures/reading.svg)

> On the 21st, before dawn, Mercury [was above] Spica by 2½ cubits.

The words in brackets supply the lost direction, inferred from Mercury’s position almost due north of Spica. An earlier note proposed Spica but gave the wrong cuneiform spelling. The position of the name at the end of a line emerged from comparing the two texts.

Scribes sometimes put a star’s name and the distance from it on separate lines. On [BM 30739](https://www.ebl.lmu.de/library/BM.30739), line 11 ends with Venus above Spica and line 12 begins with “2 cubits.” On [BM 35525](https://www.ebl.lmu.de/library/BM.35525), line 12 ends with the Moon behind another star in Virgo, γ Virginis. Line 13 begins with “2½ cubits” and goes on to night 27, just as line 7′ goes on to night 22 on BM 32270. The transliterations preserve these line breaks. The English translations give each observation in full on the first line.

These [two examples](analysis/README.md#two-line-breaks-in-other-diaries) support the proposed line break. Whether the two fragments came from the same tablet is a separate question.

In [two comparisons of the writing](results/signs.csv), BM 32252 ranked closest to BM 32270, even with the passage omitted. Both comparisons use many of the same photographs. A separate tablet, [BM 35184](https://www.ebl.lmu.de/library/BM.35184), also names the end of month VI in year 38. The disputed entry is missing there. The two fragments could preserve the same account on different tablets. The photographs cannot establish whether the broken edges touch.

## How to cite the calendar study

The authors of [Babylonian Dating](https://github.com/tingyuansen/Babylonian_Dating/tree/8e06f1d744fbe00490ba3b041f42ef169fbe564a#how-to-cite) request the following citation for their data and code.

L. Carrit Delgado Pinheiro, Y.-S. Ting, J. Clindaniel, L. Li, Y. Liang and N. Shroff, Automated, auditable dating of the Babylonian Astronomical Diaries with language models and astronomical tools, [arXiv:2610.34297](https://arxiv.org/abs/2610.34297) (2026).

<details>
<summary>BibTeX</summary>

```bibtex
@article{CarritDelgadoPinheiro2026,
  author        = {Carrit Delgado Pinheiro, Lucas and Ting, Yuan-Sen and Clindaniel, Jon and Li, Lu and Liang, Yingbin and Shroff, Ness},
  title         = {Automated, auditable dating of the {Babylonian Astronomical Diaries} with language models and astronomical tools},
  journal       = {arXiv e-prints},
  year          = {2026},
  eprint        = {2610.34297},
  archivePrefix = {arXiv},
  doi           = {10.48550/arXiv.2610.34297},
  url           = {https://arxiv.org/abs/2610.34297}
}
```

</details>

---

This analysis draws on publicly available photographs, transcriptions and astronomical data, with assistance from AI. The study involved no in-person examination of the fragments. The analysis has not been peer reviewed.

## License

The original Python code in [`analysis/`](analysis/) is available under the [MIT License](LICENSE).

The article, data, results and figures are outside the scope of this license. Third-party materials retain their original terms. See [Scope and sources](analysis/README.md#scope-and-sources) for credits and licenses.
