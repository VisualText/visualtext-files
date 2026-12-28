# -*- coding: utf-8 -*-
"""
gen_pt_fst.py -- make the Portuguese transducers of languages/Portuguese:

    pt-morph.att         every form in pt-full.kbb and pt-verbs-extra.kbb
    pt-morph-guess.att   guesses at words that are in neither, by their ending

    python python/gen_pt_fst.py            write both, then check them
    python python/gen_pt_fst.py --check    only check what is there

NLP++ (engine 5.0.0) uses a transducer in kb/user to analyze the words the
dictionary doesn't have. See Help/markdown/Transducers.md. No other program is
needed: this script writes the AT&T text format itself.

The attributes have the names en-full.kbb uses, so that one rule can serve both
languages. pt-full.kbb keeps its own:

    pos=v s pron art        pos=verb noun pro det; the others are the same
    raiz=                   root=
    gen=m f c               gender=masculine feminine common
    num=s p                 number=singular plural
    pes=1 2 3               person=1 2 3
    inf=1                   vform=inf
    tem=p pi pp pmp         tense=present imperfect past pluperfect
        fps fpt                   future conditional
        ps pis fs           mood=subjunctive, tense=present imperfect future
        ia                  mood=imperative
        ip                  vform=persinf (infinitivo pessoal)
        ger part            vform=ger pastpart

Some forms have the same attributes as another form of the word. These get one
more, which the .kbb files don't have (see mark):

    clitic=1             a verb before -lo, -la, -nos...: cantamo, cantá, fê
    degree=diminutive    casinha, casita
    degree=superlative   altíssimo, paupérrimo

Licence. This script is MIT. pt-morph.att is made from pt-full.kbb and stays
under its licence, the GNU GPL v3: see THIRD-PARTY-NOTICES.md. The guesser's
rules are written by hand, below, and are MIT.
"""
import collections
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from gen_pt_verbs import conjugate

DIR = os.path.join(os.path.dirname(HERE), "languages", "Portuguese")
SOURCES = ["pt-full.kbb", "pt-verbs-extra.kbb"]
EPS = "@0@"
ANY = "@_IDENTITY_SYMBOL_@"

POS = {"v": "verb", "s": "noun", "pron": "pro", "art": "det"}
VALUES = {
    "gen": ("gender", {"m": "masculine", "f": "feminine", "c": "common"}),
    "num": ("number", {"s": "singular", "p": "plural"}),
    "pes": ("person", {"1": "1", "2": "2", "3": "3"}),
}
TENSES = {
    "p": "tense=present", "pi": "tense=imperfect", "pp": "tense=past",
    "pmp": "tense=pluperfect", "fps": "tense=future", "fpt": "tense=conditional",
    "ps": "mood=subjunctive tense=present", "pis": "mood=subjunctive tense=imperfect",
    "fs": "mood=subjunctive tense=future", "ia": "mood=imperative",
    "ip": "vform=persinf", "ger": "vform=ger", "part": "vform=pastpart",
}


def translate(reading):
    """A reading, as in a .kbb or from conjugate() -> (root, ('pos=verb', ...))"""
    root, out = None, []
    if isinstance(reading, str):
        reading = dict(pair.split("=", 1) for pair in re.split(r",\s*", reading.strip()))
    for name, val in reading.items():
        val = str(val)
        if name == "raiz":
            root = val
        elif name == "pos":
            out.insert(0, "pos=" + POS.get(val, val))
        elif name == "tem":
            out += TENSES[val].split()
        elif name == "inf":
            out.append("vform=inf")
        else:
            attr, vals = VALUES[name]
            out.append(attr + "=" + vals[val])
    return root, tuple(out)


def read_kbb(path):
    """Yield (form, root, attributes) for each reading of a .kbb."""
    word = None
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\r\n")
            if line.startswith("    "):
                root, attrs = translate(line.split(":", 1)[1])
                yield word, root or word, attrs
            elif line.startswith("  "):
                word = line.strip().rstrip(":")


def pairs(form, root, attrs):
    """An analysis as (upper, lower) symbols: the letters both share, then the
    rest of the form, the rest of the root and the tags."""
    n = 0
    while n < min(len(form), len(root)) and form[n] == root[n]:
        n += 1
    out = [(c, c) for c in form[:n]]
    up = list(root[n:]) + ["+" + a for a in attrs]
    low = list(form[n:])
    for i in range(max(len(up), len(low))):
        out.append((up[i] if i < len(up) else EPS, low[i] if i < len(low) else EPS))
    return tuple(out)


class Automaton:
    """The smallest automaton for a sorted list of sequences (Daciuk et al. 2000)."""

    def __init__(self):
        self.arcs, self.final = [{}], [False]
        self.free, self.known = [], {}
        self.path, self.last = [0], ()

    def new(self):
        if self.free:
            s = self.free.pop()
            self.arcs[s], self.final[s] = {}, False
            return s
        self.arcs.append({})
        self.final.append(False)
        return len(self.arcs) - 1

    def settle(self, depth):
        """Replace the states of the last sequence beyond DEPTH by equal ones."""
        while len(self.path) - 1 > depth:
            s = self.path.pop()
            key = (self.final[s], tuple(self.arcs[s].items()))
            same = self.known.setdefault(key, s)
            if same != s:
                self.arcs[self.path[-1]][self.last[len(self.path) - 1]] = same
                self.free.append(s)

    def add(self, seq):
        n = 0
        while n < min(len(seq), len(self.last)) and seq[n] == self.last[n]:
            n += 1
        self.settle(n)
        for sym in seq[n:]:
            s = self.new()
            self.arcs[self.path[-1]][sym] = s
            self.path.append(s)
        self.final[self.path[-1]] = True
        self.last = seq

    def write(self, path):
        """Write it, numbering the states from the start. Returns its size."""
        self.settle(0)
        num, todo, arcs = {0: 0}, [0], 0
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            for s in todo:
                for (up, low), to in self.arcs[s].items():
                    if to not in num:
                        num[to] = len(num)
                        todo.append(to)
                    f.write("%d\t%d\t%s\t%s\n" % (num[s], num[to], up, low))
                    arcs += 1
                if self.final[s]:
                    f.write("%d\n" % num[s])
        return len(num), arcs


# ---------------------------------------------------------------- the guesser

# Endings that say what a word is. New verbs are nearly all in -ar, and only the
# endings that are rarely anything else are here: -o, -a, -as, -e, -es and -em
# end every other kind of word.
VERB_ENDINGS = """ar ou ei aram arão ando ava avam avas ávamos arei ará arás aremos
    aria ariam arias aríamos asse assem asses ássemos aste amos armos arem
    ado ada ados adas""".split()

NOUN_ENDINGS = [
    # singular, plural, gender
    ("ção", "ções", "feminine"), ("são", "sões", "feminine"),
    ("dade", "dades", "feminine"), ("agem", "agens", "feminine"),
    ("ência", "ências", "feminine"), ("ância", "âncias", "feminine"),
    ("ismo", "ismos", "masculine"), ("mento", "mentos", "masculine"),
    ("dor", "dores", "masculine"),
    ("eza", "ezas", "feminine"), ("ista", "istas", "common"),
]
ADJ_ENDINGS = [
    # masculine, feminine, and their plurals; the root is the masculine
    ("oso", "osa", "osos", "osas"), ("ico", "ica", "icos", "icas"),
    ("ivo", "iva", "ivos", "ivas"),
]
ADJ_COMMON = [("ável", "áveis"), ("ível", "íveis"), ("al", "ais"), ("ante", "antes")]


def guesses():
    """(ending of the form, ending of the root, attributes)"""
    out = []
    verb = conjugate("xar")
    for form, readings in verb.items():
        if form[1:] in VERB_ENDINGS:
            for r in readings:
                out.append((form[1:], "ar", translate(r)[1]))
    for sing, plur, gender in NOUN_ENDINGS:
        for form, num in (sing, "singular"), (plur, "plural"):
            out.append((form, sing, ("pos=noun", "gender=" + gender, "number=" + num)))
    for forms in ADJ_ENDINGS:
        for i, form in enumerate(forms):
            out.append((form, forms[0], ("pos=adj", "gender=" + ("feminine" if i % 2 else "masculine"),
                                         "number=" + ("plural" if i > 1 else "singular"))))
    for sing, plur in ADJ_COMMON:
        for form, num in (sing, "singular"), (plur, "plural"):
            out.append((form, sing, ("pos=adj", "gender=common", "number=" + num)))
    for form, num in ("dora", "singular"), ("doras", "plural"):
        out.append((form, "dor", ("pos=noun", "gender=feminine", "number=" + num)))
    out.append(("mente", "mente", ("pos=adv",)))
    return out


def write_guesser(path):
    """Two letters or more, then an ending. State 2 is the stem's loop."""
    letters = sorted(set("abcdefghijklmnopqrstuvwxyzáàâãéêíóôõúüç"))
    arcs = []
    for a, b in (0, 1), (1, 2), (2, 2):
        # Letters the endings use are named; any other goes by ANY.
        arcs += [(a, b, c, c) for c in letters + [ANY]]
    auto = Automaton()
    for seq in sorted({pairs(*g) for g in guesses()}):
        auto.add(seq)
    auto.settle(0)
    ids = {0: 2}
    todo, final = [0], []
    for s in todo:
        for (up, low), to in auto.arcs[s].items():
            if to not in ids:
                ids[to] = len(ids) + 2
                todo.append(to)
            arcs.append((ids[s], ids[to], up, low))
        if auto.final[s]:
            final.append(ids[s])
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for a in arcs:
            f.write("%d\t%d\t%s\t%s\n" % a)
        for s in final:
            f.write("%d\n" % s)
    return len(ids) + 2, len(arcs)


# ------------------------------------------------------------------ the check

class Transducer:
    """Looks words up in an .att file as the engine does."""

    def __init__(self, path):
        self.arcs, self.final, self.named = collections.defaultdict(list), set(), set()
        with open(path, encoding="utf-8") as f:
            for line in f:
                p = line.rstrip("\n").split("\t")
                if len(p) == 1:
                    self.final.add(p[0])
                else:
                    self.arcs[p[0]].append((p[1], p[2], p[3]))
                    self.named.update(p[2:])

    def lookup(self, word):
        """The set of (root, attributes)."""
        out, todo = set(), [("0", 0, "", ())]
        while todo:
            s, i, root, attrs = todo.pop()
            if i == len(word) and s in self.final:
                out.add((root, attrs))
            for to, up, low in self.arcs[s]:
                j = i
                if low != EPS:
                    if i == len(word) or not (word[i] == low or
                                              (low == ANY and word[i] not in self.named)):
                        continue
                    j = i + 1
                if up == ANY:
                    todo.append((to, j, root + word[i], attrs))
                elif up == EPS:
                    todo.append((to, j, root, attrs))
                elif up[0] == "+" and len(up) > 1:
                    todo.append((to, j, root, attrs + (up[1:],)))
                else:
                    todo.append((to, j, root + up, attrs))
        return out


def plain(word):
    """Without accents."""
    return "".join(c for c in unicodedata.normalize("NFD", word) if not unicodedata.combining(c))


DEGREES = [("diminutive", re.compile(r"(.+)(?:inh|it)[oa]s?$")),
           ("superlative", re.compile(r"(.+)(?:íssim|érrim|ílim)[oa]s?$|(p)éssim[oa]s?$"))]
NOT_DIMINUTIVE = {"minha", "minhas", "rainha", "rainhas"}      # Of meu and rei.


def degree(form, root):
    """bonitinho from bonito is a diminutive. bonita isn't, nor is traquito from
    traquite: only their last vowel differs."""
    if form not in NOT_DIMINUTIVE:
        for name, ending in DEGREES:
            m, of_root = ending.match(form), ending.match(root)
            if m and plain(form.rstrip("s"))[:-1] != plain(root)[:-1] and not (
                    of_root and len(of_root.group(1) or "") >= len(m.group(1) or "")):
                return name
    return None


def mark(all_entries):
    """Tell apart the forms of a word that have the same attributes."""
    forms = collections.defaultdict(set)
    for form, root, attrs in all_entries:
        forms[root, attrs].add(form)
    infinitives = {form for form, _, attrs in all_entries
                   if attrs == ("pos=verb", "vform=inf") and form.endswith("r")}

    out = set()
    for form, root, attrs in all_entries:
        if attrs[0] != "pos=verb":
            name = degree(form, root)
            if name:
                attrs += ("degree=" + name,)
        elif attrs == ("pos=verb", "vform=inf") and not form.endswith("r"):
            # The .kbb has cantá, of cantá-lo, as an infinitive of its own.
            for verb in form + "r", form[:-1] + plain(form[-1]) + "r":
                if verb in infinitives:
                    root, attrs = verb, attrs + ("clitic=1",)
                    break
        # Before -lo a verb loses its last -r, -s or -z, and may gain an accent:
        # cantamos, cantamo-lo; fez, fê-lo.
        elif any(f[-1] in "rsz" and plain(f[:-1]) == plain(form) for f in forms[root, attrs]):
            attrs += ("clitic=1",)
        # cantá alone is listed as the personal infinitive, without cantar.
        elif ("vform=persinf" in attrs and "number=singular" in attrs
              and "person=2" not in attrs and not form.endswith("r")):
            attrs += ("clitic=1",)
        out.add((form, root, attrs))
    return out


def entries():
    out = set()
    for name in SOURCES:
        out.update(read_kbb(os.path.join(DIR, name)))
    return mark(out)


def check(all_entries, att, guess):
    want = collections.defaultdict(set)
    for form, root, attrs in all_entries:
        want[form].add((root, attrs))
    fst = Transducer(att)
    wrong = [w for w in want if fst.lookup(w) != want[w]]
    print("%d words, %d wrong %s" % (len(want), len(wrong), wrong[:5]))

    # How good are the guesses, on words whose readings we know?
    fst = Transducer(guess)
    kinds = collections.defaultdict(lambda: [0, 0])
    guessed = 0
    for w in want:
        got = fst.lookup(w)
        guessed += bool(got)
        known = {(r, a[0]) for r, a in want[w]}
        for kind in {a[0] for _, a in got}:
            kinds[kind][0] += 1
            kinds[kind][1] += any((r, a[0]) in known for r, a in got if a[0] == kind)
    print("guesser: a guess for %d words" % guessed)
    for kind, (n, ok) in sorted(kinds.items()):
        print("  %-9s %7d words, right root and part of speech for %d%%" % (kind, n, 100 * ok // n))
    return not wrong


def main():
    att = os.path.join(DIR, "pt-morph.att")
    guess = os.path.join(DIR, "pt-morph-guess.att")
    all_entries = entries()
    if "--check" not in sys.argv:
        auto = Automaton()
        for seq in sorted(pairs(*e) for e in all_entries):
            auto.add(seq)
        print("pt-morph: %d readings, %d states, %d arcs" % ((len(all_entries),) + auto.write(att)))
        print("pt-morph-guess: %d states, %d arcs" % write_guesser(guess))
    return 0 if check(all_entries, att, guess) else 1


if __name__ == "__main__":
    sys.exit(main())
