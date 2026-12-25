"""Link the Roman value on the ital axis of STAT to the Italic (format 3, linked value 1).

The UFO features can only write format 1 axis values, so gftools builder runs this on each static font after it
is built (see sources/config.yaml). It changes the font in place."""
import sys

from fontTools.ttLib import TTFont


def main(path):
    font = TTFont(path)
    stat = font["STAT"].table
    axes = [a.AxisTag for a in stat.DesignAxisRecord.Axis]
    for v in stat.AxisValueArray.AxisValue:
        if v.Format == 1 and axes[v.AxisIndex] == "ital" and v.Value == 0:
            v.Format = 3
            v.LinkedValue = 1.0
    font.save(path)


if __name__ == "__main__":
    main(sys.argv[1])
