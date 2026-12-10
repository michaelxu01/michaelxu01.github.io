#!/usr/bin/env python3
"""Convert static/publications.bib + data/publications_extra.toml into
data/publications.json, which Hugo reads as site.Data.publications.

Standard library only (Python 3.11+ for tomllib). Run with: make pubs
"""

import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BIB = ROOT / "static" / "publications.bib"
EXTRAS = ROOT / "data" / "publications_extra.toml"
OUT = ROOT / "data" / "publications.json"

MONTHS = {
    "jan": "January", "feb": "February", "mar": "March", "apr": "April",
    "may": "May", "jun": "June", "jul": "July", "aug": "August",
    "sep": "September", "oct": "October", "nov": "November", "dec": "December",
}


# --------------------------------------------------------------------------
# Minimal BibTeX parser: handles "quoted" and {braced} values (with nested
# braces), bare numbers/macros, and # concatenation. Skips @comment,
# @preamble and @string blocks.
# --------------------------------------------------------------------------
class BibError(ValueError):
    pass


def _skip_ws(s, i):
    while i < len(s) and s[i].isspace():
        i += 1
    return i


def _read_delimited(s, i, close):
    """Read from s[i] (an opening '"' or '{') to its matching close.
    Returns (inner_text, index_after_close)."""
    depth = 0
    j = i + 1
    while j < len(s):
        c = s[j]
        if c == "\\":
            j += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            if depth == 0 and close == "}":
                return s[i + 1:j], j + 1
            depth -= 1
        elif c == '"' and close == '"' and depth == 0:
            return s[i + 1:j], j + 1
        j += 1
    raise BibError(f"unterminated value starting at offset {i}")


def _read_value(s, i):
    """Read a field value (possibly concatenated with #). Returns (str, i)."""
    parts = []
    while True:
        i = _skip_ws(s, i)
        c = s[i]
        if c == '"':
            text, i = _read_delimited(s, i, '"')
        elif c == "{":
            text, i = _read_delimited(s, i, "}")
        else:
            m = re.compile(r"[^\s,#}]+").match(s, i)
            if not m:
                raise BibError(f"bad value at offset {i}")
            word, i = m.group(0), m.end()
            text = MONTHS.get(word.lower(), word)
        parts.append(text)
        i = _skip_ws(s, i)
        if i < len(s) and s[i] == "#":
            i += 1
            continue
        return "".join(parts), i


def parse_bib(s):
    entries = []
    for m in re.finditer(r"@(\w+)\s*\{", s):
        etype = m.group(1).lower()
        if etype in ("comment", "preamble", "string"):
            continue
        i = m.end()
        km = re.compile(r"\s*([^,\s]+)\s*,").match(s, i)
        if not km:
            raise BibError(f"missing cite key at offset {i}")
        entry = {"type": etype, "key": km.group(1), "fields": {}}
        i = km.end()
        while True:
            i = _skip_ws(s, i)
            if s[i] == "}":
                break
            fm = re.compile(r"([\w-]+)\s*=").match(s, i)
            if not fm:
                raise BibError(f"bad field in {entry['key']} at offset {i}")
            value, i = _read_value(s, fm.end())
            entry["fields"][fm.group(1).lower()] = value
            i = _skip_ws(s, i)
            if s[i] == ",":
                i += 1
        entries.append(entry)
    return entries


# --------------------------------------------------------------------------
# Display helpers
# --------------------------------------------------------------------------
LATEX_SUBS = [
    (r"\\textdegree\{\}", "°"), (r"\\approx\{\}", "≈"),
    (r"\\&", "&"), (r"\\%", "%"), (r"\\_", "_"), (r"\\\$", "$"),
    (r'\\"\{?(\w)\}?', lambda m: m.group(1) + "\u0308"),
    (r"\\'\{?(\w)\}?", lambda m: m.group(1) + "\u0301"),
    (r"\\`\{?(\w)\}?", lambda m: m.group(1) + "\u0300"),
    (r"\\~\{?(\w)\}?", lambda m: m.group(1) + "\u0303"),
    (r"---", "—"), (r"--", "–"), (r"~", " "),
]


SUBSCRIPT = str.maketrans("0123456789+-=()aehijklmnoprstuvx",
                          "₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑₕᵢⱼₖₗₘₙₒₚᵣₛₜᵤᵥₓ")


def _subscript(m):
    s = m.group(1) or m.group(2)
    sub = s.translate(SUBSCRIPT)
    return sub if all(c != o for c, o in zip(sub, s)) else "_" + s


def clean(text):
    """Turn a BibTeX value into plain display text."""
    import unicodedata
    text = text.replace(r"\{", "{").replace(r"\}", "}")
    for pat, rep in LATEX_SUBS:
        text = re.sub(pat, rep, text)
    # BaTiO_{3}, $_3$, _{m}  ->  BaTiO₃, ₃, ₘ
    text = re.sub(r"_(?:\{([^{}]*)\}|(\w))", _subscript, text)
    text = text.replace("{", "").replace("}", "").replace("$", "")
    return unicodedata.normalize("NFC", re.sub(r"\s+", " ", text).strip())


def parse_authors(author_str, me_names):
    authors = []
    for raw in re.split(r"\s+and\s+", author_str, flags=re.I):
        raw = raw.strip()
        equal = "*" in raw  # co-first / equal-contribution marker
        raw = raw.replace("*", "")
        me = any(m.lower() in raw.lower() for m in me_names)
        name = raw
        if "," in name:
            last, first = (p.strip() for p in name.split(",", 1))
            name = f"{first} {last}"
        authors.append({"name": clean(name), "me": me, "equal": equal})
    return authors


def render_citation(entry):
    fields = ",\n".join(f"  {k} = {{{v}}}" for k, v in entry["fields"].items())
    return f"@{entry['type']}{{{entry['key']},\n{fields}\n}}"


def main():
    entries = parse_bib(BIB.read_text(encoding="utf-8"))
    extras = tomllib.loads(EXTRAS.read_text(encoding="utf-8"))
    global_me = [extras["me_author"]] if extras.get("me_author") else []
    per_entry = extras.get("entries", {})

    unknown = set(per_entry) - {e["key"] for e in entries}
    if unknown:
        print(f"warning: extras for unknown cite keys: {sorted(unknown)}", file=sys.stderr)

    pubs = []
    for e in entries:
        f = e["fields"]
        ex = per_entry.get(e["key"], {})
        get = lambda k: clean(f.get(k, ""))
        doi = f.get("doi", "").strip()
        links = [{"name": "Main URL", "url": f["url"].strip()}] if f.get("url") else []
        links += ex.get("links", [])
        pubs.append({
            "key": e["key"],
            "title": get("title"),
            "authors": parse_authors(f.get("author", ""), global_me + ex.get("me", [])),
            "journal": get("journal") or get("booktitle"),
            "date": get("year"),
            "pdf": f.get("pdf", "").strip() or (f"https://doi.org/{doi}" if doi else ""),
            "image": ex.get("image", ""),
            "description": ex.get("description", ""),
            "abstract": re.sub(r"^Abstract\s*", "", get("abstract")),
            "citation": render_citation(e),
            "links": links,
        })

    # Newest first; Python's sort is stable, so same-year entries keep bib order.
    pubs.sort(key=lambda p: int(p["date"]) if p["date"].isdigit() else 0, reverse=True)

    OUT.write_text(json.dumps(pubs, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {len(pubs)} publication(s) to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
