# Adire

Adire (Àdìrẹ, the Yoruba indigo resist-dyed cloth) is a high-contrast display typeface with an italic, made to set a phrase beside Irawo.

Adire is drawn in code on Irawo's skeleton, so it shares Irawo's squared rounds, square dots and single-storey a and g. It adds high contrast, with thick downstrokes and hairline horizontals, hairline slab serifs on the capitals, and a flat entry flag on lowercase stems.

The Italic is the same drawing slanted 11 degrees at build time, with the accents placed on the upright letters and slanted with them.

It comes in Regular and Italic, and covers Google Fonts Latin Core, including full Polish and Yoruba with stacked tone marks positioned in GPOS.

## Styles

Italic, Regular

## Building

`sources/` holds the UFO sources, with the kerning and the mark and tnum features. To build the fonts from them
with Google Fonts' builder:

```
make build
```

This sets up a Python environment from `requirements.txt` and runs `gftools builder sources/config.yaml`. The
outlines are already quadratic and have no overlaps, so the config tells the builder to keep them as they are.

The letters themselves are drawn by the Python scripts in `scripts/irawo/`. To draw the fonts again from them:

```
make draw
```

`make test` checks the fonts with fontspector's Google Fonts profile and stops if it finds a FAIL. The reports are
written to `out/fontspector/`. It skips one check, `googlefonts/repo/dirname_matches_nameid_1`, because that check
looks for the `ofl/adire/` folder of the google/fonts repository, and the fonts in this repository are in `fonts/ttf/`.

`make proof` makes HTML proofs in `out/proof/`.

GitHub Actions runs `make build` and `make test` on every push and pull request. The fonts and the fontspector reports
are saved with each run, and the report is also shown on the run's summary page.

## Author

Gideon Awolesi

## License

This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is copied in
OFL.txt, and is also available with a FAQ at https://openfontlicense.org
