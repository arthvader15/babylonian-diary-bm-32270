# Reproducing the date proposed for BM 32270

From the root of the repository, use Python 3.11 or later. The calculation takes about half a minute on the machine used for the study. The only dependency is [Astronomy Engine](https://github.com/cosinekitty/astronomy) 2.1.19. Once installed, the checks run offline.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest discover -s analysis -v
.venv/bin/python analysis/run.py --check
```

[The driver](run.py) verifies the [13 input checksums](../results/sources.sha256), then recomputes four CSV tables and four SVG figures. The `--check` option compares the new files with the saved versions without writing to them. Omit that option to rebuild [results](../results) and [figures](../figures).

## 1. Search for the month

Lines 8–10 of [BM 32270](https://www.ebl.lmu.de/library/BM.32270) supply three tests. On night 23, Venus was below θ Ophiuchi. On nights 24 and 25, the Moon was in front of β Virginis and Mars respectively. The first observation belongs to the evening and the other two to the hours before sunrise. The identification of the partially preserved name on night 24 follows Hunger’s edition.

[search.py](search.py) applies the tests to positions calculated for Babylon (32.543395° N, 44.422236° E) using [JPL DE441](https://ssd.jpl.nasa.gov/planets/eph_export.html) and [Skyfield](https://rhodesmill.org/skyfield/). In the three compressed tables, `x` and `y` are differences in ecliptic longitude and latitude in degrees, positive east and north. Both altitudes (`h` and `b`) must exceed zero. Venus must lie south of its star by more than 0° and at most 10°.

| Limits | Maximum Venus offset east or west | Moon longitude relative to star or Mars | Maximum Moon offset north or south |
| --- | ---: | ---: | ---: |
| Narrow | 2° | −10° to −1° | 8° |
| Medium | 4° | −14° to 0° | 10° |
| Broad | 7° | −18° to +2° | 12° |

The same limits apply on both lunar mornings. The broadest test allows a small error in direction. All three tests run at 25, 45 and 75 minutes from sunset or sunrise. The central comparison uses 45 minutes and the narrow limits. These are interpretations of damaged entries. The text gives no exact time for any of the three observations.

The calendar search allows a one-day shift in either direction for each of 8,670 months. The second search starts on every evening across the same period. Each position table contains 256,036 rows. Outside the calendar, the lunar columns are blank when Venus already fails the broadest test. Both searches use the same astronomical measurements.

[sky.py](sky.py) independently recalculates the calendar search from the [calendar](../data/calendar.tsv) and [32 stars](../data/stars.tsv) using Astronomy Engine. It applies Hipparcos proper motion from epoch 1991.25 and measures offsets in the J2000 ecliptic frame. At 45 minutes, it keeps one extra date after night 24. The Mars comparison removes that date. [All 27 combinations](../results/search.csv) include the intermediate counts.

The integer `first_day_jdn` is the Julian day number at noon after the first evening. For 1587635, that noon falls on 16 September 367 BCE in the Julian calendar. Night 1 began the previous evening. Night 21 ended on the morning of 6 October. Astronomical year −366 corresponds to 367 BCE.

## 2. Compare the surviving years

At 45 minutes, the medium limits admit [four first evenings](../results/candidates.csv). [Mercury’s rising time](../data/mercury_rise.tsv) enters at this stage. The interval is positive when Mercury rose before the Sun. A blank indicates no prior rise in the morning window. Altitude above the horizon alone cannot establish visibility in twilight.

The two more plausible years give very different distances west of Mars. The plot compares the longitude differences on night 25 with [twelve measurements](../data/mars_examples.tsv) converted at two degrees per cubit. This small sample cannot determine the probability of a date. Several tentative readings earlier in the month favor 570 BCE.

## 3. Test the reading across the break

The 2½ cubits survive on line 7 of BM 32270. Assigning them to Mercury on line 6 implies a distance of roughly 5°. The [star comparison](../results/mercury.csv) ranks the 32 reference stars on each candidate morning by [angular separation](../data/primary_mercury.tsv) and also checks which distance comes closest to 5°. Both tests select Spica in both years. The result helps identify the missing word but does little to choose between the dates.

The [line references](../data/spica_lines.tsv) distinguish the dated diary A from a duplicate passage on tablet B. Only column IV, line 9′ of A ends with Spica. The proposed reading puts it opposite line 6′ of BM 32270. A local note proposed Spica but gave its cuneiform spelling incorrectly. The full diary was already available and part of the previous month had been consulted. The note has no independently verified timestamp. The position at the line ending and the proposed arrangement followed inspection of the text. The [drawing](figures.py) shifts the right outline by 6 mm for legibility. On the reverse of [BM 32252](https://www.ebl.lmu.de/library/BM.32252) the groove between columns IV and III lies to the right of Spica. The two endpoints in [layout.json](../data/layout.json) under `32252.ruling` describe the measured part of this groove in millimetres, in the same coordinates as the outline. The drawing extends the color division to the edges of the fragment. The arrows indicate reading order. Their length does not measure a gap in the clay.

### Two line breaks in other diaries

Compare the last word of each line with the first signs of the next line on the front of the tablet. The English translations give the complete sense of the observation on the first line, so use the transliteration to check where the line breaks on the clay.

| Diary and lines | End of the first line | Beginning of the next line |
| --- | --- | --- |
| [BM 30739](https://www.ebl.lmu.de/library/BM.30739), 11–12 · [AD −194 B](https://oracc.org/adsd/adart2/X201942) | Venus above Spica (α Virginis) | 2 cubits |
| [BM 35525](https://www.ebl.lmu.de/library/BM.35525), 12–13 · [AD −168 D](https://oracc.org/adsd/adart2/X201684) | The Moon behind γ Virginis | 2½ cubits, then night 27 |

The first example puts Spica at a line ending. The second has the same distance and transition to the next night as BM 32270, where the next entry is night 22. These are examples of scribal practice. Neither supplies evidence for the year or establishes physical contact between the two pieces.

## 4. Compare the writing

[signs.py](signs.py) compares seven common signs. Each sign type on a photograph has a mean vector of 144 measurements of edge direction. The calculation subtracts the mean for that sign across photographs, normalizes the remaining vector to unit length, then averages the dot products over sign types shared by a pair. The adjusted version also subtracts the photograph’s common offset before normalization.

The 2026 comparison requires five shared sign types and the 2024 comparison requires three. [The table](../results/signs.csv) distinguishes a fragment’s rank among peers of BM 32270 from a pair’s rank among all eligible pairs. For the last comparison, [replacement measurements](../data/without_passage.tsv) omit detected signs whose centers fall on lines 4′–8′ of BM 32270 or in the area of column IV on BM 32252. The full sample still supplies the means. These are comparisons of photographic features. Lighting, texture and the choice of sign locations can affect the result. The two sets of sign locations draw on many of the same photographs.

## Scope and sources

The primary search starts from tabulated positions. The second program calculates positions afresh for the calendar dates. The text and image checks start from line references and measured features. Reproducing the rankings cannot establish authorship or a physical join. The package omits raw photographs, the full ephemeris and the exploratory 3D reconstructions.

### Editions and catalogue records

- Abraham J. Sachs. [British Museum](https://austriaca.at/?arp=0x003db2e6). In Hermann Hunger (ed.), *Astronomical Diaries and Related Texts from Babylonia*, IV. [*Undated Diaries and Addenda. Including Materials by Abraham J. Sachs*](https://doi.org/10.1553/978OEAW90325). Vienna, Verlag der Österreichischen Akademie der Wissenschaften, 2022, pp. 107–108.
- The electronic Babylonian Library (eBL) credits Heinrich with the transliteration of BM 32270 and Stadhouders, Hunger and Jiménez with revisions.
- BM.32270, eBL edition ([https://www.ebl.lmu.de/library/BM.32270](https://www.ebl.lmu.de/library/BM.32270)), accessed 12/14/2026.
- “ADART 4, p. 107, BM 032270 Artifact Entry.” (2025) 2025. Cuneiform Digital Library Initiative (CDLI). June 16, 2025. [https://cdli.earth/P556819](https://cdli.earth/P556819).
- Abraham J. Sachs and Hermann Hunger. *Astronomical Diaries and Related Texts from Babylonia*, I. *Diaries from 652 B.C. to 262 B.C.* Vienna, Verlag der Österreichischen Akademie der Wissenschaften, 1988, pp. 128–138, plates 20–21 (A) and 22 (B).
- Reinhard Pirngruber, Maya Rinderer and Craig A. Harris. *Astronomical Diaries Digital*, Austrian Academy of Sciences, ORACC, FWF P 30311. AD −366 A, [http://oracc.org/adsd/adart1/X103661](http://oracc.org/adsd/adart1/X103661).
- The eBL edition of BM 32149 credits Sachs and Hunger for the transliteration. BM 32252 and BM 32529 are catalogued with BM 32149. BM 35184 preserves a parallel account.
- BM.32149, eBL edition ([https://www.ebl.lmu.de/library/BM.32149](https://www.ebl.lmu.de/library/BM.32149)), accessed 12/14/2026.
- BM.32252, eBL edition ([https://www.ebl.lmu.de/library/BM.32252](https://www.ebl.lmu.de/library/BM.32252)), accessed 12/14/2026.
- BM.32529, eBL edition ([https://www.ebl.lmu.de/library/BM.32529](https://www.ebl.lmu.de/library/BM.32529)), accessed 12/14/2026.
- BM.35184, eBL edition ([https://www.ebl.lmu.de/library/BM.35184](https://www.ebl.lmu.de/library/BM.35184)), accessed 12/14/2026.
- “LBAT 183\* (+) LBAT 184\* (+) LBAT 351\* Artifact Entry.” (2007) 2025. Cuneiform Digital Library Initiative (CDLI). May 27, 2025. [https://cdli.earth/P364409](https://cdli.earth/P364409).
- “LBAT 0186 Artifact Entry.” (2007) 2025. Cuneiform Digital Library Initiative (CDLI). March 25, 2025. [https://cdli.earth/P364411](https://cdli.earth/P364411).
- The [introduction](https://www.caeno.org/pdf/F011A_Diary%20Intro%20All.pdf) and [table of reference stars](https://caeno.org/pdf/F011B_Normal%20Table.pdf) are from volume I.
- The [eBL editions](https://www.ebl.lmu.de/about/library) are licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The passages quoted in translation have been abridged and adapted under the same terms. The proposed restorations are part of this analysis.

### Sources for the line breaks

- Abraham J. Sachs and Hermann Hunger. *Astronomical Diaries and Related Texts from Babylonia*, II. *Diaries from 261 B.C. to 165 B.C.* Vienna, Verlag der Österreichischen Akademie der Wissenschaften, 1989. AD −194 B, obverse 11–12, plates 121–122, and AD −168 D, obverse 12–13, plate 161.
- Reinhard Pirngruber, Maya Rinderer and Craig A. Harris. *Astronomical Diaries Digital*, Austrian Academy of Sciences, ORACC, FWF P 30311. [AD −194 B](https://oracc.org/adsd/adart2/X201942) and [AD −168 D](https://oracc.org/adsd/adart2/X201684).
- The eBL editions credit Sachs and Hunger for both transliterations.
- BM.30739, eBL edition ([https://www.ebl.lmu.de/library/BM.30739](https://www.ebl.lmu.de/library/BM.30739)), accessed 12/14/2026.
- BM.35525, eBL edition ([https://www.ebl.lmu.de/library/BM.35525](https://www.ebl.lmu.de/library/BM.35525)), accessed 12/14/2026.

### Parallels for Cancer

- BM.32443, eBL edition ([https://www.ebl.lmu.de/library/BM.32443](https://www.ebl.lmu.de/library/BM.32443)), accessed 12/14/2026.
- BM.35531, eBL edition ([https://www.ebl.lmu.de/library/BM.35531](https://www.ebl.lmu.de/library/BM.35531)), accessed 12/14/2026.

### Measurements west of Mars

- BM.34362, eBL edition ([https://www.ebl.lmu.de/library/BM.34362](https://www.ebl.lmu.de/library/BM.34362)), accessed 12/14/2026.
- VAT.4924, eBL edition ([https://www.ebl.lmu.de/library/VAT.4924](https://www.ebl.lmu.de/library/VAT.4924)), accessed 12/14/2026.
- BM.41007, eBL edition ([https://www.ebl.lmu.de/library/BM.41007](https://www.ebl.lmu.de/library/BM.41007)), accessed 12/14/2026.
- BM.34638, eBL edition ([https://www.ebl.lmu.de/library/BM.34638](https://www.ebl.lmu.de/library/BM.34638)), accessed 12/14/2026.
- BM.34728, eBL edition ([https://www.ebl.lmu.de/library/BM.34728](https://www.ebl.lmu.de/library/BM.34728)), accessed 12/14/2026.
- BM.36710, eBL edition ([https://www.ebl.lmu.de/library/BM.36710](https://www.ebl.lmu.de/library/BM.36710)), accessed 12/14/2026.
- BM.46229, eBL edition ([https://www.ebl.lmu.de/library/BM.46229](https://www.ebl.lmu.de/library/BM.46229)), accessed 12/14/2026.
- BM.47751, eBL edition ([https://www.ebl.lmu.de/library/BM.47751](https://www.ebl.lmu.de/library/BM.47751)), accessed 12/14/2026.
- BM.34915, eBL edition ([https://www.ebl.lmu.de/library/BM.34915](https://www.ebl.lmu.de/library/BM.34915)), accessed 12/14/2026.
- VAT.5047, eBL edition ([https://www.ebl.lmu.de/library/VAT.5047](https://www.ebl.lmu.de/library/VAT.5047)), accessed 12/14/2026.
- BM.46034, eBL edition ([https://www.ebl.lmu.de/library/BM.46034](https://www.ebl.lmu.de/library/BM.46034)), accessed 12/14/2026.
- BM.46058, eBL edition ([https://www.ebl.lmu.de/library/BM.46058](https://www.ebl.lmu.de/library/BM.46058)), accessed 12/14/2026.

### Calendar

L. Carrit Delgado Pinheiro, Y.-S. Ting, J. Clindaniel, L. Li, Y. Liang and N. Shroff, Automated, auditable dating of the Babylonian Astronomical Diaries with language models and astronomical tools, [arXiv:2610.34297](https://arxiv.org/abs/2610.34297) (2026).

The [calendar and inventory](https://github.com/tingyuansen/Babylonian_Dating/tree/8e06f1d744fbe00490ba3b041f42ef169fbe564a) are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The search uses selected calendar columns reformatted as a table of 8,670 months. See the [authors’ BibTeX entry](../README.md#how-to-cite-the-calendar-study).

### Chronology and alternative dates

- Richard A. Parker and Waldo H. Dubberstein. *Babylonian Chronology 626 B.C.–A.D. 75*. Providence, Brown University Press, 1956.
- Chris Bennett. [Babylonian to Julian Conversion: Babylonian Calendar](https://www.instonebrewer.com/TyndaleSites/Egypt/ptolemies/chron/babylonian/chron_bab_cal.htm).

### Astronomical data and software

- Ryan S. Park, William M. Folkner, James G. Williams and Dale H. Boggs. [The JPL Planetary and Lunar Ephemerides DE440 and DE441](https://doi.org/10.3847/1538-3881/abd414). *The Astronomical Journal* 161, 105 (2021).
- NASA/JPL Solar System Dynamics. Data retrieved on 2026, December 13. [JPL Planetary and Lunar Ephemerides](https://ssd.jpl.nasa.gov/planets/eph_export.html) and [Horizons System](https://ssd.jpl.nasa.gov/horizons/). The position tables give angular differences and altitudes calculated for Babylon using DE441. Horizons supplied a separate check on selected positions.
- ESA, 1997, The Hipparcos and Tycho Catalogues, ESA SP-1200. Credit: ESA. [Catalogue and terms of use](https://www.cosmos.esa.int/web/hipparcos/catalogues), [CC BY-NC 3.0 IGO](https://creativecommons.org/licenses/by-nc/3.0/igo/deed.en).
- This research used [Hipparcos Main Catalog](https://heasarc.gsfc.nasa.gov/W3Browse/star-catalog/hipparcos.html) data provided by the [High Energy Astrophysics Science Archive Research Center (HEASARC)](https://heasarc.gsfc.nasa.gov/docs/heasarc/acknow.html), a service of the Astrophysics Science Division at NASA/GSFC.
- Brandon Rhodes. [Skyfield: High precision research-grade positions for planets and Earth satellites in Python](https://ui.adsabs.harvard.edu/abs/2019ascl.soft07024R). *Astrophysics Source Code Library*, ascl:1907.024 (2019). [Skyfield](https://rhodesmill.org/skyfield/) version 1.55.
- Don Cross. [Astronomy Engine](https://github.com/cosinekitty/astronomy), Python version 2.1.19.

### Signs and photographs

- Che, W. (2026). *OCRed Cuneiform Signs from the eBL Platform in October 2025* [Data set]. Zenodo. [https://doi.org/10.5281/zenodo.18863050](https://doi.org/10.5281/zenodo.18863050)
- Jiménez, E. (2024). *OCRed Cuneiform Signs from the eBL Platform* [Data set]. Zenodo. [https://doi.org/10.5281/zenodo.14009952](https://doi.org/10.5281/zenodo.14009952)
- Wentao Che and Enrique Jiménez released the two datasets under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Computer-detected sign locations were used to measure the directions of edges in the photographs.
- Alberto Giannese photographed BM 32270 and BM 32252. Ivor Kerslake photographed BM 32149. Photographs from LMU Munich via the [electronic Babylonian Library](https://www.ebl.lmu.de/about), British Museum collection.

### Model used to check the reconstruction

- britishmuseum. (2026). *Clay cuneiform tablet* (Enriched) [Data set]. Zenodo. [https://doi.org/10.5281/zenodo.21530177](https://doi.org/10.5281/zenodo.21530177)
- [BM 33066](https://www.britishmuseum.org/collection/object/W_1878-1107-4) © The Trustees of the British Museum, via Sketchfab and Objaverse 1.0. The model served only to check the reconstruction method.
- The [Zenodo record](https://zenodo.org/records/21530177) gives CC BY-NC-SA 4.0 in the description and CC BY-NC-SA 2.0 in the metadata. The model is excluded from the reproduction files.

### Numerals

- French Ministry of Culture and Musée d’Archéologie nationale. [Mesopotamian mathematics](https://archeologie.culture.gouv.fr/orient-cuneiforme/en/mesopotamian-mathematics), *Orient cunéiforme*.
- J. J. O’Connor and E. F. Robertson. [Babylonian numerals](https://mathshistory.st-andrews.ac.uk/HistTopics/Babylonian_numerals/). *MacTutor History of Mathematics*, University of St Andrews, December 2000.
- John Baez. [The Mathematics of Planet Earth](https://math.ucr.edu/home/baez/planet/planet_sheffield.pdf#page=34). British Mathematical Colloquium, 25 March 2013, slide 34.
