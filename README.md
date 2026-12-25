# Adire

Adire (Àdìrẹ, the Yoruba indigo resist-dyed cloth) is a high-contrast display typeface with an italic, made to set a phrase beside Irawo.

Adire is drawn in code on Irawo's skeleton, so it shares Irawo's squared rounds, square dots and single-storey a and g. It adds high contrast, with thick downstrokes and hairline horizontals, hairline slab serifs on the capitals, and a flat entry flag on lowercase stems.

The Italic is the same drawing slanted 11 degrees at build time, with the accents placed on the upright letters and slanted with them.

It comes in Regular and Italic, and covers Google Fonts Latin Core, including full Polish and Yoruba with stacked tone marks positioned in GPOS.

## Styles

Italic, Regular

## Building

The letters are drawn by the Python scripts in `scripts/irawo/`. To draw the fonts again from them:

```
pip install -r requirements.txt
python scripts/irawo/build.py --family adire --gf --version 1.000 --out fonts/ttf
```

`sources/` holds UFOs exported from those fonts, with the kerning and the mark and tnum features, so the
fonts can also be built with fontmake. The outlines are already quadratic and have no overlaps, so
fontmake keeps them as they are:

```
fontmake -u sources/*.ufo -o ttf --keep-overlaps --keep-direction --output-dir fonts/ttf
```

## Author

Gideon Awolesi

## License

This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is copied in
OFL.txt, and is also available with a FAQ at https://openfontlicense.org
