"""Phase 3 placeholder text (replaced by gen/text.py in Phase 4): '/account' line + a short
name/city line, with a slot-by-slot TOKENS template built from the same pieces."""
import numpy as np

_B = ["GLOBAL", "TRADING", "HOLDINGS", "INDUSTRIES", "PARTNERS", "SERVICES", "GROUP", "SYSTEMS"]
_K = ["LTD", "AG", "SA", "GMBH", "LLC", "PLC"]
_F = ["JOHN", "MARIA", "ANNA", "PETER", "LI", "AHMED", "SOFIA", "DAVID"]
_S = ["SMITH", "ROSSI", "MULLER", "WANG", "GARCIA", "KHAN", "SILVA", "NOVAK"]
_C = ["LONDON", "PARIS", "ZURICH", "SINGAPORE", "BERLIN", "MADRID", "SYDNEY", "TOKYO"]


def acct_token(body: str, is_iban: bool) -> str:
    if is_iban:
        return f"<iban:{len(body)}>"
    return "<chr:" + "".join("9" if c.isdigit() else ("A" if c.isalpha() else c) for c in body) + ">"


def render(rng, body, is_iban, is_b, cc):
    n = len(body)
    out_d, out_t = np.empty(n, object), np.empty(n, object)
    r = rng.integers(0, 8, (n, 3))
    for i in range(n):
        city = _C[r[i, 2]]
        if is_b[i]:
            nm = f"{_B[r[i, 0]]} {_K[r[i, 1] % 6]}"
            tn = f"<business:{len(_B[r[i, 0]])}> <company_keyword:{len(_K[r[i, 1] % 6])}>"
        else:
            nm = f"{_F[r[i, 0]]} {_S[r[i, 1]]}"
            tn = f"<first_name:{len(_F[r[i, 0]])}> <last_name:{len(_S[r[i, 1]])}>"
        out_d[i] = f"/{body[i]}\n{nm} {city} {cc[i]}"
        out_t[i] = f"/{acct_token(body[i], is_iban[i])}\n{tn} <city:{cc[i]}:{len(city)}> <country_code:{cc[i]}>"
    return out_d, out_t
