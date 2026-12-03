"""Token-level reader for the two IVTFF transliterations used in this repository.

The reader keeps what the earlier bag-of-words reader in text-analysis/corpus/analyze.py drops:
the kind of separator in front of every token (clear space, doubtful space,
drawing gap), the position of each token in its line, paragraph marks, the
locator that says how a locus sits relative to the previous one, and the page
variables (quire, bifolio, illustration type, Currier language, Davis hand).

Nothing here assigns a sound or a meaning. "Unit" means an EVA character, except
that the bench groups ch, sh, cth, ckh, cph and cfh count as one unit each.

Format reference: R. Zandbergen, IVTFF format 2.0.1 (issue 2.0.2, 8 July 2025),
https://www.voynich.nu/software/ivtt/IVTFF_format.pdf
"""
import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path

SHA256 = {
    "ZL3b-n.txt": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    "IT2a-n.txt": "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
}
EDITIONS = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt"}
SECTIONS = {"T": "text", "H": "herbal", "A": "astronomical", "Z": "zodiac",
            "B": "biological", "C": "cosmological", "P": "pharmaceutical", "S": "stars"}
ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUTS = ROOT / "inputs/transcriptions"

PAGE = re.compile(r"^<(f\w+)>\s+<!\s*(.*?)>\s*$")
LOCUS = re.compile(r"^<(f\w+)\.(\d+),(.)([A-Z][a-z0-9])>\s*(.*)$")
UNIT = re.compile(r"c[tkpf]h|ch|sh|[a-z]")
PLAIN = re.compile(r"[a-z]+")


@dataclass
class Token:
    text: str            # first reading, ligature braces removed
    sep: str             # separator before it: '^' locus start, '.', ',', '-' drawing gap
    flags: str           # '' if plain; else letters from a(lternative) l(igature) s(pecial) u(nreadable)
    index: int = 0       # position in the locus, from 0
    para_start: bool = False
    para_end: bool = False

    @property
    def clean(self):
        return not self.flags and PLAIN.fullmatch(self.text) is not None

    @property
    def units(self):
        return UNIT.findall(self.text)


@dataclass
class Locus:
    page: str
    number: int
    locator: str         # @ + * = & ~ /  (see IVTFF table 8)
    kind: str            # P0 P1 Pb Pc Pr Pt, L?, C?, R?
    tokens: list = field(default_factory=list)
    hand: str = ""
    comments: list = field(default_factory=list)

    @property
    def ident(self):
        return f"{self.page}.{self.number}"


@dataclass
class Page:
    name: str
    variables: dict
    loci: list = field(default_factory=list)

    @property
    def quire(self):
        return self.variables.get("Q", "")

    @property
    def bifolio(self):
        return self.variables.get("Q", "") + self.variables.get("B", "")

    @property
    def section(self):
        return SECTIONS.get(self.variables.get("I", ""), "")

    @property
    def language(self):
        return self.variables.get("L", "")

    @property
    def leaf(self):
        m = re.match(r"f(\d+)", self.name)
        return m[1] if m else "Ros"


def read_bytes(name, inputs=None):
    raw = (Path(inputs or DEFAULT_INPUTS) / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA256[name]:
        raise ValueError(f"Checksum differs for {name}")
    return raw.decode("ascii")


def _tokens(text):
    """Split the transliterated text of one locus. Returns tokens, text tags, comments."""
    tokens, tags, comments = [], {}, []
    buf, flags, sep = [], set(), "^"
    pending_start = False

    def close(next_sep):
        nonlocal buf, flags, sep, pending_start
        if buf:
            order = "".join(c for c in "alsu" if c in flags)
            tokens.append(Token("".join(buf), sep, order, len(tokens), pending_start))
            pending_start = False
            buf, flags = [], set()
            sep = next_sep
        elif next_sep == "-" or sep == "^":
            # a gap directly after another separator, or leading separators
            sep = next_sep if sep != "^" else "^"

    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c == "<":
            j = text.index(">", i)
            tag = text[i:j + 1]
            if tag in ("<->", "<~>"):
                close("-")
            elif tag == "<%>":
                pending_start = True
            elif tag == "<$>":
                close(sep)
                if tokens:
                    tokens[-1].para_end = True
            elif tag.startswith("<@"):
                tags[tag[2]] = tag[4]
            else:
                comments.append(tag[2:-1])
            i = j + 1
        elif c in ".,":
            close(c)
            i += 1
        elif c == "[":
            j = text.index("]", i)
            buf.append(text[i + 1:j].split(":")[0].replace("{", "").replace("}", ""))
            flags.add("a")
            i = j + 1
        elif c == "{":
            j = text.index("}", i)
            buf.append(text[i + 1:j])
            flags.add("l")
            i = j + 1
        elif c == "@":
            j = text.index(";", i)
            buf.append(text[i:j + 1])
            flags.add("s")
            i = j + 1
        elif c == "?":
            buf.append("?")
            flags.add("u")
            i += 1
        elif c.isspace():
            i += 1
        else:
            buf.append(c)
            i += 1
    close(sep)
    return tokens, tags, comments


def parse(raw):
    pages, current, hand = [], None, ""
    for line in raw.splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        header = PAGE.match(line)
        if header:
            variables = dict(re.findall(r"\$(\w)=(\S)", header[2]))
            current = Page(header[1], variables)
            hand = variables.get("H", "")
            pages.append(current)
            continue
        m = LOCUS.match(line)
        if not m:
            raise ValueError(f"Unparsed line: {line[:60]}")
        page, number, locator, kind, text = m.groups()
        assert page == current.name
        if locator == "!":          # text that does not exist in the manuscript
            continue
        tokens, tags, comments = _tokens(text)
        if "H" in tags:
            hand = tags["H"]
        current.loci.append(Locus(page, int(number), locator, kind, tokens, hand, comments))
    return pages


def load(edition="ZL", inputs=None):
    """Return the list of Page objects for 'ZL' or 'IT'."""
    return parse(read_bytes(EDITIONS[edition], inputs))


def first_unit(text):
    m = UNIT.match(text)
    return m[0] if m else ""


def last_unit(text):
    units = UNIT.findall(text)
    return units[-1] if units else ""


def paragraph_lines(pages, kinds=("P0", "P1")):
    """Yield (page, locus, line_role) for running paragraph text.

    line_role is 'first' for a line that opens a paragraph, 'only' if it also closes
    it, 'last' for a closing line and 'mid' otherwise. Roles come from the <%> and <$>
    marks of the edition, so the two editions can disagree.
    """
    for page in pages:
        for locus in page.loci:
            if locus.kind not in kinds or not locus.tokens:
                continue
            start = locus.tokens[0].para_start
            end = locus.tokens[-1].para_end
            role = "only" if start and end else "first" if start else "last" if end else "mid"
            yield page, locus, role
