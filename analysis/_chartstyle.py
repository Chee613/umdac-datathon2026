"""Shared chart helper: enlarge the text drawn inside the plot area.

The deck and dashboard show charts at 31-58% of their drawn size, so in-chart text
(tick labels, axis labels, value labels, legends, panel titles) is scaled by TEXT_SCALE.
Figure-level text (the chart title and subtitle written with f.text) keeps its size.
Call enlarge(f) just before savefig.
"""
TEXT_SCALE = 1.3


def enlarge(f, k=TEXT_SCALE):
    for ax in f.axes:
        for t in ax.texts:  # value labels, notes and annotations
            t.set_fontsize(t.get_fontsize() * k)
        for t in (ax.title, ax._left_title, ax._right_title, ax.xaxis.label, ax.yaxis.label):
            t.set_fontsize(t.get_fontsize() * k)
        for axis, name in ((ax.xaxis, "x"), (ax.yaxis, "y")):
            ticks = axis.get_major_ticks()
            if ticks:
                ax.tick_params(axis=name, which="both", labelsize=ticks[0].label1.get_fontsize() * k)
        leg = ax.get_legend()
        if leg:
            for t in leg.get_texts():
                t.set_fontsize(t.get_fontsize() * k)
