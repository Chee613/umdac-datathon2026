# v35 experiment: receiver text from real layouts (not shipped)

Idea: draw each receiver's text layout (field order, punctuation, house-number masks, noise words, line
structure) from real per-country/type frequencies (`world_ben_layouts.npz`, 220 KB, 87% coverage), fill it
with the account's fake name/address, and leave the rare tail to the grammar.

Result on the ordered samples (2026-11-30): layout match improved (layout TV 0.39 -> 0.18, real-vs-real 0.15)
but score.py fell 99.09 (v34) -> 98.99. Receiver text features doubled in distance (sum 0.47 -> 0.87): the worst
were numerical tag lengths, separators, last_name counts, line counts and noise-word counts. Generation slowed
from ~150 s to ~275 s. Reverted; kept here for reference.
