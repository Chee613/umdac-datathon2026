"""Compare the raw CSV formatting of two files column by column.

For each column it records: quoted vs unquoted, empty fields, and a "shape" of the raw text
(digits -> 9, letters -> A, other chars kept) for numeric-like columns, plus line endings.
Usage: python format_audit.py ORIGINAL.csv GENERATED.csv [n_rows]
"""
import re
import sys
from collections import Counter, defaultdict


def records(path, n_rows):
    """Yield (fields, quoted_flags, line_ending) for the first n_rows data records."""
    with open(path, "rb") as fh:
        data = fh.read(1 << 30)  # up to 1 GiB, enough for n_rows
    text = data.decode("utf-8", errors="replace")
    i, n = 0, len(text)
    rec_no = -1
    while i < n and rec_no < n_rows:
        fields, quoted = [], []
        while True:
            if i < n and text[i] == '"':
                i += 1
                buf = []
                while i < n:
                    c = text[i]
                    if c == '"':
                        if i + 1 < n and text[i + 1] == '"':
                            buf.append('"')
                            i += 2
                            continue
                        i += 1
                        break
                    buf.append(c)
                    i += 1
                fields.append("".join(buf))
                quoted.append(True)
            else:
                j = i
                while j < n and text[j] not in ",\r\n":
                    j += 1
                fields.append(text[i:j])
                quoted.append(False)
                i = j
            if i < n and text[i] == ",":
                i += 1
                continue
            # end of record
            if text.startswith("\r\n", i):
                le, i = "CRLF", i + 2
            elif i < n and text[i] == "\n":
                le, i = "LF", i + 1
            else:
                le = "EOF"
            break
        rec_no += 1
        yield rec_no, fields, quoted, le


def shape(s, maxlen=24):
    s = re.sub(r"[0-9]", "9", s)
    s = re.sub(r"[A-Za-z]", "A", s)
    s = re.sub(r"9+", "9+", s)
    s = re.sub(r"A+", "A+", s)
    return s[:maxlen]


def profile(path, n_rows):
    header = None
    q = defaultdict(Counter)
    shp = defaultdict(Counter)
    les = Counter()
    nf = Counter()
    for rec_no, fields, quoted, le in records(path, n_rows):
        if rec_no == 0:
            header = fields
            les["header:" + le] += 1
            continue
        les[le] += 1
        nf[len(fields)] += 1
        for name, f, qq in zip(header, fields, quoted):
            kind = ("Q" if qq else "U") + ("empty" if f == "" else "")
            q[name][kind] += 1
            shp[name][shape(f)] += 1
    return header, q, shp, les, nf


if __name__ == "__main__":
    a, b = sys.argv[1], sys.argv[2]
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 100000
    ha, qa, sa, la, na = profile(a, n)
    hb, qb, sb, lb, nb = profile(b, n)
    print("header A:", ha)
    print("header B:", hb)
    print("line endings A:", dict(la), " B:", dict(lb))
    print("field counts A:", dict(na), " B:", dict(nb))
    for col in hb:
        print(f"\n== {col}")
        print("   quoting A:", dict(qa.get(col, {})))
        print("   quoting B:", dict(qb.get(col, {})))
        ta = sum(sa[col].values()) or 1
        tb = sum(sb[col].values()) or 1
        keys = [k for k, _ in (sa[col] + sb[col]).most_common(8)]
        for k in keys:
            print(f"   shape {k!r:28s} A {sa[col][k] / ta:8.4%}  B {sb[col][k] / tb:8.4%}")
        onlyb = [k for k in sb[col] if k not in sa[col]]
        if onlyb:
            mass = sum(sb[col][k] for k in onlyb) / tb
            print(f"   shapes only in B: {len(onlyb)} ({mass:.4%} of rows) e.g. {onlyb[:5]}")
