# -*- coding: utf-8 -*-
"""
gen_morph.py -- make the morphology file of a language from its full lexicon:

    languages/Portuguese/pt-morph.kbb   from pt-full.kbb and pt-verbs-extra.kbb
    languages/Spanish/es-morph.kbb      from es-full.kbb
    languages/English/en-morph.kbb      from en-full.kbb

    python python/gen_morph.py --nlp path/to/nlp.exe [pt] [es] [en]
    python python/gen_morph.py --nlp path/to/nlp.exe --check

NLP++ (engine 5.1.0) uses such a file in kb/user to analyze the words the
dictionary doesn't have, and to make forms with inflect(). The engine is also
needed here: "nlp -MORPH" finds the classes, and reads the file back for the
check. This writes over the files, so changes made by hand are lost.

The attributes have the names en-full.kbb uses, so that one rule can serve all
the languages. The Portuguese and Spanish lexicons keep their own:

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

In Portuguese, some forms have the same attributes as another form of the word.
These get one more, which the lexicon doesn't have (see mark):

    clitic=1             a verb before -lo, -la, -nos...: cantamo, cantá, fê
    negative=1           the command after "não", of tu and vós: cantes, canteis
    degree=diminutive    casinha, casita
    degree=superlative   altíssimo, paupérrimo
    degree=augmentative  golaço, sapatão, mansarrão

Of the forms that still have the same attributes, the best is the one inflect()
gives, and the others have weight=1: constri after constrói, cantase after
cantara, childes after children.

The Spanish ordinals have a number for a root, raiz=100. Here it is the word:
root=centésimo.

Licence. This script is MIT, and so are the guess-... classes, which are written
by hand below. The rest of each file stays under the licence of its lexicon:
see THIRD-PARTY-NOTICES.md.
"""
import argparse
import collections
import os
import re
import subprocess
import sys
import tempfile
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from gen_pt_verbs import conjugate

LANGUAGES = os.path.join(os.path.dirname(HERE), "languages")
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
        # en-full.kbb has blanks between the attributes, the others commas.
        commas = "," in reading or "raiz=" in reading
        reading = dict(pair.split("=", 1) for pair in re.split(r",\s*" if commas else r"\s+",
                                                               reading.strip()))
    for name, val in reading.items():
        val = str(val)
        if name in ("raiz", "root"):
            root = val
        elif name == "pos":
            out.insert(0, "pos=" + POS.get(val, val))
        elif name == "tem":
            out += TENSES[val].split()
        elif name == "inf":
            out.append("vform=inf")
        elif name in VALUES:
            attr, vals = VALUES[name]
            out.append(attr + "=" + vals[val])
        elif not name.startswith("freq_"):
            out.append(name + "=" + val)
    return root, tuple(out)


# The order of the attributes in a reading, and of the readings in a class.
ORDER = ["pos", "vform", "mood", "tense", "person", "gender", "number"]
RANK = {name: i for i, name in enumerate("""
    pos=noun pos=adj pos=verb
    vform=inf vform=base vform=pres vform=pres3sg vform=past
    mood=subjunctive mood=imperative vform=persinf vform=ger vform=pastpart
    tense=present tense=imperfect tense=past tense=pluperfect tense=future
    tense=conditional
    person=1 person=2 person=3 gender=masculine gender=feminine gender=common
    number=singular number=plural""".split(), 1)}


def in_order(attrs):
    return tuple(sorted(attrs, key=lambda a: (ORDER + [a.split("=")[0]]).index(a.split("=")[0])))


def rank(attrs):
    """Infinitive, present, past... imperative, participles; in each, by person,
    gender and number."""
    get = {a.split("=")[0]: RANK.get(a, 99) for a in attrs}
    pos, vform, mood, tense, person, gender, number = (get.get(name, 0) for name in ORDER)
    if tense and vform <= RANK["vform=past"] and not mood:
        vform = RANK["vform=base"] if vform == RANK["vform=base"] else RANK["vform=pres"]
    return (pos, max(vform, mood), tense, number if person else 0, person, gender, number)


def read_kbb(path):
    """Yield (form, root, attributes) for each reading of a .kbb."""
    word = None
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\r\n")
            if line.startswith("    "):
                line = line.split(":", 1)[1]
                root, attrs = translate(line)
                yield word, root or word, in_order(attrs)
            elif line.startswith("  "):
                word = line.strip().rstrip(":")


def pairs(form, root, attrs, weight=0):
    """An analysis as (upper, lower, weight) symbols: the letters both share, then
    the rest of the form, the rest of the root and the tags."""
    n = 0
    while n < min(len(form), len(root)) and form[n] == root[n]:
        n += 1
    out = [(c, c, 0) for c in form[:n]]
    up = list(root[n:]) + ["+" + a for a in attrs]
    low = list(form[n:])
    for i in range(max(len(up), len(low))):
        out.append((up[i] if i < len(up) else EPS, low[i] if i < len(low) else EPS, 0))
    out[-1] = out[-1][:2] + (weight,)
    return tuple((("@_SPACE_@" if u == " " else u), ("@_SPACE_@" if l == " " else l), w)
                 for u, l, w in out)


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
                for (up, low, weight), to in self.arcs[s].items():
                    if to not in num:
                        num[to] = len(num)
                        todo.append(to)
                    f.write("%d\t%d\t%s\t%s%s\n" % (num[s], num[to], up, low,
                                                   "\t%g" % weight if weight else ""))
                    arcs += 1
                if self.final[s]:
                    f.write("%d\n" % num[s])
        return len(num), arcs


# ---------------------------------------------------- the Portuguese guesser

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
    # These are adjectives too: partido trabalhista, força motivadora.
    for form, gender, num in (("dor", "masculine", "singular"), ("dora", "feminine", "singular"),
                              ("dores", "masculine", "plural"), ("doras", "feminine", "plural")):
        out.append((form, "dor", ("pos=adj", "gender=" + gender, "number=" + num)))
    for form, num in ("ista", "singular"), ("istas", "plural"):
        out.append((form, "ista", ("pos=adj", "gender=common", "number=" + num)))
    out.append(("mente", "mente", ("pos=adv",)))
    return out


def guess_classes():
    """The same as classes of the file, which no word uses. An unknown word with a
    capital is nearly always a name: Fernando isn't a form of fernar. So guess=lower,
    but not for -mente, which no name ends in. (Before 5.1.1 the engine takes
    guess=lower for guess=1.)"""
    classes = collections.OrderedDict()
    for form, root, attrs in guesses():
        classes.setdefault((root, attrs[0]), []).append((form, in_order(attrs[1:])))
    out = ["    # For words that aren't below: these endings say what a word is."]
    for (root, pos), rows in classes.items():
        name = "guess-%s-%s" % (pos[4:], root)
        out.append("    %s: %s root=-%s" % (name, pos, root))
        rows.sort(key=lambda r: rank(r[1]))
        for i, (form, attrs) in enumerate(rows, 1):
            out.append("      m%02d: %s" % (i, " ".join(("end=-" + form,) + attrs +
                                                 ("guess=1" if root == "mente" else "guess=lower",))))
    return out


# ------------------------------------------------------------------ the check

class Transducer:
    """Looks words up in an .att file as the engine does."""

    def __init__(self, path):
        self.arcs, self.final, self.named = collections.defaultdict(list), set(), set()
        with open(path, encoding="utf-8") as f:
            for line in f:
                p = line.rstrip("\n").split("\t")
                if len(p) < 3:
                    self.final.add(p[0])
                else:
                    self.arcs[p[0]].append((p[1], p[2], p[3]))
                    self.named.update(p[2:4])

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


def plain_vowels(word):
    """Without accents, but with its ç and tildes: cristãmente."""
    return "".join(plain(c) if c not in "çãõ" else c for c in word)


def plain(word):
    """Without accents."""
    return "".join(c for c in unicodedata.normalize("NFD", word) if not unicodedata.combining(c))


DEGREES = [("diminutive", re.compile(r"(.+)(?:inh|it)[oa]s?$")),
           ("superlative", re.compile(r"(.+)(?:íssim|érrim|ílim)[oa]s?$|(p)éssim[oa]s?$")),
           ("augmentative", re.compile(r"(.{3,}?)(?:ão|ões|onas?|aç[oa]s?)$"))]
# Of meu, rei and perdiz.
NO_DEGREE = {"minha", "minhas", "rainha", "rainhas", "perdigão", "perdigões"}


def degree(form, root):
    """bonitinho from bonito is a diminutive. bonita isn't, nor is traquito from
    traquite: only their last vowel differs. So with monótona, of monótono."""
    if form not in NO_DEGREE:
        for name, ending in DEGREES:
            m, of_root = ending.match(form), ending.match(root)
            if m and plain(form.rstrip("s"))[:-1] != plain(root)[:-1] and not (
                    of_root and len(of_root.group(1) or "") >= len(m.group(1) or "")):
                return name
    return None


def mark(all_entries):
    """Tell apart the forms of a word that have the same attributes."""
    # The .kbb lists canta and (não) cantes as the same imperative. The negative
    # ones of tu and vós are the present subjunctive, and all end in -s; no
    # affirmative one does.
    all_entries = {(form, root, attrs + ("negative=1",)
                    if "mood=imperative" in attrs and "person=2" in attrs and form.endswith("s")
                    else attrs) for form, root, attrs in all_entries}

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


# ---------------------------------------------------- the best of several forms

def choose(all_entries, cost, root_first=True):
    """Give weight 1 to every form that has the attributes of a better one. The
    root itself is the best, unless COST decides that too."""
    forms = collections.defaultdict(set)
    for form, root, attrs in all_entries:
        forms[root, attrs].add(form)
    out = {}
    for (root, attrs), some in forms.items():
        best = min(some, key=lambda form: (root_first and form != root,) + cost(form, root, attrs) + (form,))
        for form in some:
            out[form, root, attrs] = int(form != best)
    return out


# Portuguese words with two sets of forms: how the usual one starts or ends. The
# first pattern that fits the root counts.
PT_USUAL = [(re.compile(root + "$"), re.compile(form)) for root, form in (
    # constrói, constroem, but instrui, instruem
    ("(?:auto|des)?(?:con|de)struir", ".*str[óo]"), ("(?:in|ob)struir", "(?:in|ob)stru"),
    ("(?:des)?negociar", ".*negoci"), ("agenciar", "agenci"), ("comerciar", "comerci"),
    ("(?:entre)?ouvir", ".*ouç"), ("redescobrir", "redescub|redescobert"),
    ("(?:des)?entupir", ".*entop"), ("escupir", "escop"), ("cerzir", "cirz"),
    ("doer", "doa"), ("(?:des|en)?cobrir", ".*cobert"), (".*escrever", ".*escrit"),
    ("gastar", "gast[oa]s?$"),
    ("mau", "p"), ("nobre", "nobil"), ("ancião", "anciãos"), ("cão", "cães"),
    ("aldeão|guardião|serrão|sultão|.*cirurgião", ".*ões"), ("(?:bre|bei)[tr]ão", ".*ãs?$"),
)]


POSSESSIVE = {"meu", "teu", "seu", "nosso", "vosso"}


def adverbs(all_entries):
    """Those in -mente that the lexicon lacks, such as principalmente, made from the
    feminine of its adjectives: rapidamente, of rápida. As with those it has, the
    adverb is its own root."""
    known = {form for form, _, _ in all_entries}
    out = set()
    for form, root, attrs in all_entries:
        if attrs[0] == "pos=adj" and "number=singular" in attrs and "gender=masculine" not in attrs \
                and "degree=" not in " ".join(attrs) and form.isalpha() and root not in POSSESSIVE:
            # portuguesmente, superiormente: from the masculine, but assustadoramente.
            if root.endswith(("ês", "ior")):
                form = root
            out.add(plain_vowels(form) + "mente")
    return {(form, form, ("pos=adv",)) for form in out - known}


def portuguese():
    folder = os.path.join(LANGUAGES, "Portuguese")
    out = set()
    for name in "pt-full.kbb", "pt-verbs-extra.kbb":
        out.update(read_kbb(os.path.join(folder, name)))
    out = mark(out)
    out |= adverbs(out)

    def cost(form, root, attrs):
        start = next((f for r, f in PT_USUAL if r.match(root)), None)
        verb = "pos=verb" in attrs
        return (int(bool(start and not start.match(form))),
                # The lexicon has a few plurals as singulars: imperadores.
                int("number=singular" in attrs and "person=2" not in attrs and form.endswith("s")),
                # conduz, faz, before conduze, faze; delinque before delinqúe.
                int(bool(verb and re.search(r"[aeu][zr]e$|qú", form))),
                # trabalhadora, before trabalhadeira, and so in its diminutives.
                int(bool(not verb and root.endswith("or") and
                         re.search(r"(eir|triz|tric|driz|dric|our)[a-z]*$", form))),
                # monitores, avais, before monitors, avales.
                int(bool(not verb and "number=plural" in attrs and
                         re.search(r"[rxz]s$|les$", form) and re.search("[rxzl]$", root))),
                # casinha before casita, altíssimo before altérrimo.
                int(bool(re.search(r"it[oa]s?$|érrim[oa]s?$", form)) and "degree=" in " ".join(attrs)),
                # fritado before frito: "tinha fritado".
                int("vform=pastpart" in attrs and not start and not re.search(r"d[oa]s?$", form)),
                -len(os.path.commonprefix([plain(form), plain(root)])), len(form),
                -len(os.path.commonprefix([form, root])))
    return choose({(form, root, in_order(attrs)) for form, root, attrs in out}, cost)


# Spanish words with two sets of forms: how the usual one starts.
ES_USUAL = {
    "apostar": "apuest", "aterrar": "aterr", "atestar": "atest", "atorar": "ator",
    "emparentar": "emparent", "enrocar": "enroc|enroqu", "erguir": "yerg", "asolar": "asol",
    "engrosar": "engros", "antedecir": "antedic", "subyacer": "subyac|subyazc",
    "yacer": "yac|yazc", "roer": "roa|roá|roo", "corroer": "corroa|corroá|corroo",
    "raer": "raig", "rehuir": "rehúy", "placer": "plac", "pudrir": "pudr", "ir": "vamos",
    "proveer": "provist", "desproveer": "desprovist", "oprimir": "oprimid",
    "prescribir": "prescrit", "freír": "frit", "refreír": "refrit", "sofreír": "sofrit", "romper": "rot", "requerir": "requerid",
    "imprimir": "impres", "reimprimir": "reimpres", "reasumir": "reasumid", "arromper": "arrompid",
    "cualquiera": "cualesquiera",
}


def accent_is_wrong(form):
    """polonéses, éste, naciónes: a word stressed on the last syllable but one that
    ends in a vowel, -n or -s has no accent, except on an í or ú beside another
    vowel, as in país-es and maní-aco."""
    m = re.search(r"([aeiouü]*)([áéíóú])([aeiouü]*)[^aeiouáéíóúü]+[aeiou]+[ns]?$", form)
    return bool(m) and not m.group(3) and not (m.group(2) in "íú" and m.group(1)[-1:] in tuple("aeo"))


def spanish():
    def cost(form, root, attrs):
        start = ES_USUAL.get(root)
        verb = "pos=verb" in attrs
        last = form[len(root):] if form.startswith(root) else ""
        # The plural of a word ending in a consonant: baleares, but derricks.
        plural = 0
        if not verb and root[-1:] not in "aeiouáéíóú":
            plural = int((last == "es") != (root[-1:] in "lrndzsj") and last in ("s", "es"))
        # guaraníes, before guaranís and guaraníses.
        if root[-1:] in "íú" and "number=plural" in attrs:
            plural = ["es", "s"].index(last) if last in ("es", "s") else 2
        subj = verb and "mood=subjunctive" in attrs and "tense=imperfect" in attrs
        return (int(bool(start and not re.match(start, form))),
                int(bool(subj and re.search(r"[aeiéá]se(s|n|is|mos)?$", form))),
                int(accent_is_wrong(form)), plural, -len(os.path.commonprefix([form, root])),
                len(form))

    def word(form, root):
        """centésimo for 100, the root of centésimas; primero for that of primer."""
        if not root.isdigit():
            return root
        return re.sub("er$", "ero", re.sub("[oa]s?$", "o", form))
    return choose({(form, word(form, root), attrs) for form, root, attrs
                   in read_kbb(os.path.join(LANGUAGES, "Spanish", "es-full.kbb"))}, cost)


# English forms that are old, rare or mostly adjectives now, where the verb has a
# usual form too: they are read, but inflect() gives worked, not wrought.
SECOND = set("""
    addrest begat begirt benempt bypast clad clept yclept curst dought gan gelt
    gilt gnawn graven gript lain molten pent proven reft rove shaven slidden smit
    snuck spotlit strown sunken thriven transfixt unclad undergirt unrove uphove
    upswollen whipsawn wrought
""".split())

# Past forms that are the usual ones in American English, as this file has traveled
# and color, but that the engine's list lacks or that it has another form for.
EN_USUAL = dict(line.split(" ", 1) for line in """
arc arced
bend bent
bestride bestridden
bless blessed
burn burned
bust busted
chide chided
cleave cleaved
diagram diagrammed
dognap dognapped
dream dreamed
enrol enrolled
forbid forbade forbidden
grind ground
heave heaved
interplead interpleaded
kidnap kidnapped
knit knitted
lean leaned
leap leaped
learn learned
lie lay lain
light lit
may might
misplead mispleaded
misspell misspelled
mow mowed
nonplus nonplussed
parallel paralleled
plead pleaded
rend rent
saw sawed
slay slew slain
spell spelled
spill spilled
spit spat
spoil spoiled
symbol symboled
talc talced
thrive thrived
unlearn unlearned
wind wound
worship worshipped
""".strip().split("\n"))
# The same for the -ing form, where the spelling rules give another.
EN_ING = {"enrol": "enrolling", "kidnap": "kidnapping", "dognap": "dognapping",
          "worship": "worshipping", "diagram": "diagramming", "nonplus": "nonplussing",
          "typeset": "typesetting", "eye": "eyeing", "binge": "bingeing", "tinge": "tingeing",
          "cue": "cueing", "queue": "queuing", "ante": "anteing"}

# Nouns whose usual plural isn't the regular one. For the others that have both,
# such as aquarium, it is.
EN_PLURAL = set("""
    calf cloverleaf dwarf forehoof hoof jackknife knife leaf leatherleaf loaf midwife
    quarterstaff scarf self sheaf shinleaf wharf wife wolf
    child flatfoot foot louse mouse ox people police salesperson tenderfoot tooth
    manservant
    axilla bursa cercaria cochlea conferva fossa fovea lacuna lamella lamina larva
    amphora chela fibula mycorrhiza patella rickettsia stele
    macula maxilla nebula nova pupa scapula supernova tibia trabecula ulna vertebra
    acetabulum antiserum antrum atrium colloquium consortium continuum curriculum datum
    equilibrium flagellum honorarium inoculum labrum medium memorandum millennium
    arcanum candelabrum dictum effluvium momentum paramecium residuum scholium simulacrum
    operculum optimum phylum reticulum septum spectrum stratum symposium
    annulus aphelion perihelion
    automaton criterion etymon ganglion phenomenon taxon
    cactus calculus colossus cumulonimbus esophagus fungus genus gladiolus humerus
    incubus macronucleus meniscus micronucleus nucleus papyrus polypus pronucleus radius
    sarcophagus subgenus succubus syllabus talus terminus thallus
    appendix caudex cicatrix cortex executrix helix matrix radix spadix vertex vortex
    foramen genu plasmodesma stoma
    bandeau bijou chateau flambeau rondeau tableau trousseau
    goy krone litas seraph
""".split())
NOT_MAN = {"dolman", "dragoman", "german", "liman"}
# Nouns and verbs in -o that take -es; with others both are right, or only -s.
EN_OES = set("""
    bastinado buffalo desperado do domino echo embargo go hero mango mosquito mulatto
    no peccadillo redo stratovolcano tornado torpedo veto volcano
""".split())


def english(stems):
    """STEMS is the engine's list of irregular forms, data/words/en-stems.txt."""
    irregular = set()
    with open(stems, encoding="utf-8") as f:
        for line in f:
            words = line.split("#")[0].split()
            irregular.update((words[0], root) for root in words[1:])

    def regular(root, attrs):
        """The forms that the spelling rules give."""
        end = "s" if "number=plural" in attrs or "vform=pres3sg" in attrs else \
            "ing" if "vform=ger" in attrs else "ed"
        if end == "s":
            if re.search(r"[^aeiou]y$", root):
                return {root[:-1] + "ies"}
            if root in EN_OES:
                return {root + "es"}
            if re.search(r"^[^aeiou]*u?[aeiou]z$", root):                       # quiz
                return {root + "zes"}
            return {root + ("es" if re.search(r"(s|x|z|ch|sh)$", root) else "s")}
        if end == "ing" and re.search(r"^[^aeiou]*ie$", root):                  # die
            return {root[:-2] + "ying"}
        if re.search(r"[^aeo]e$", root):
            return {root[:-1] + end}
        if end == "ed" and re.search(r"[^aeiou]y$", root):
            return {root[:-1] + "ied"}
        if re.search(r"^[^aeiou]*[aeiou][bdfglmnprtvkz]$|(program|[^u]man|gas)$", root):   # stop
            return {root + root[-1] + end}
        return {(root[:-1] if root[-1] == "e" and end == "ed" else root) + end}

    def irregular_plural(form, root):
        if root in EN_PLURAL:
            return form not in regular(root, ("number=plural",))
        return bool(re.search("[sx]es$", form) and re.search("[sx]is$", root)       # emphases
                    and len(form) == len(root)
                    or root.endswith("man") and form.endswith("men") and root not in NOT_MAN
                    or root.endswith("hedron") and form.endswith("hedra"))

    def cost(form, root, attrs):
        if "vform=ger" in attrs or "vform=pres3sg" in attrs:
            # The lexicon has a few bare roots here: sting, torpedo.
            return (3 if form == root else
                    0 if form in ("is", "has", "does", "degasses", "nonplusses", EN_ING.get(root)) else
                    1 if form in regular(root, attrs) else 2,)
        if "number=plural" in attrs:
            if irregular_plural(form, root):
                return (0, (form, root) not in irregular)       # children, not childes
            return (1 if form in regular(root, attrs) else 2,)
        if form in EN_USUAL.get(root, "").split():
            return (0,)
        if form in SECOND and form != root:
            return (6,)
        # mown, sewn, shown are participles first, though listed as past forms too.
        if "vform=past" in attrs and re.search(r"(w|e|r)n$", form):
            return (5,)
        return (1 if form == root else 2 if (form, root) in irregular else
                3 if form in regular(root, attrs) else 4,)

    # A base form is the root itself: gan isn't one of gin.
    return choose({(form, root, attrs) for form, root, attrs
                   in read_kbb(os.path.join(LANGUAGES, "English", "en-full.kbb"))
                   if not ("vform=base" in attrs and form != root)}, cost, root_first=False)


# ------------------------------------------------------------------ the files

HEADERS = {
    "pt": """# Portuguese morphology: every form in pt-full.kbb and pt-verbs-extra.kbb, and
# adverbs in -mente made from their adjectives.
# Made by python/gen_morph.py. Derived from FreeLing's dictionary, and under the
# GNU GPL v3, not the MIT License, except the guess-... classes, which are MIT.
# See THIRD-PARTY-NOTICES.md.""",
    "es": """# Spanish morphology: every form in es-full.kbb.
# Made by python/gen_morph.py. Derived from FreeLing's dictionary, and under the
# LGPL-LR, not the MIT License. See THIRD-PARTY-NOTICES.md.""",
    "en": """# English morphology: every form in en-full.kbb.
# Made by python/gen_morph.py.""",
}


def nlp_morph(nlp, source, target):
    done = subprocess.run([nlp, "-MORPH", source, target], capture_output=True, text=True,
                          encoding="utf-8")
    if done.returncode or not os.path.exists(target):
        sys.exit("nlp -MORPH failed:\n" + done.stdout + done.stderr)


def tidy(lines, lang):
    """Put the forms of each class and word in a readable order, and add what is
    ours. Those with the same attributes keep theirs."""
    out, rows = HEADERS[lang].split("\n"), []

    def flush():
        rows.sort(key=lambda row: rank(row[1]))
        for i, (form, attrs) in enumerate(rows, 1):
            out.append("      m%02d: %s" % (i, " ".join((form,) + attrs)))
        del rows[:]

    for line in lines:
        if line.startswith("      "):
            form, *attrs = re.findall(r'(?:"(?:\\.|[^"\\])*"|[^\s"])+', line.split(":", 1)[1])
            rows.append((form, in_order(attrs)))
            continue
        flush()
        out.append(line)
        if line == "  classes" and lang == "pt":
            out += guess_classes()
    flush()
    return out


def make(lang, all_entries, nlp, path):
    auto = Automaton()
    for seq in sorted(pairs(*key, weight) for key, weight in all_entries.items()):
        auto.add(seq)
    with tempfile.TemporaryDirectory() as tmp:
        att, kbb = os.path.join(tmp, "x-morph.att"), os.path.join(tmp, "x-morph.kbb")
        auto.write(att)
        nlp_morph(nlp, att, kbb)
        with open(kbb, encoding="utf-8") as f:
            lines = tidy(f.read().splitlines(), lang)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print("%s: %d readings, %d lines, %.1f MB" % (os.path.basename(path), len(all_entries), len(lines),
                                                  os.path.getsize(path) / 1e6))


def listed(path):
    """Every (form, root, attributes): weight of an .att file without loops."""
    arcs, final = collections.defaultdict(list), {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            p = line.rstrip("\n").split("\t")
            if len(p) < 3:
                final[p[0]] = float(p[1]) if len(p) > 1 else 0
            else:
                up, low = ("" if x == EPS else " " if x == "@_SPACE_@" else x for x in p[2:4])
                arcs[p[0]].append((p[1], up, low, float(p[4]) if len(p) > 4 else 0))
    out, todo = {}, [("0", "", "", (), 0)]
    while todo:
        s, form, root, attrs, weight = todo.pop()
        if s in final:
            out[form, root, in_order(attrs)] = int(weight + final[s])
        for to, up, low, w in arcs[s]:
            if up[:1] == "+" and len(up) > 1:
                todo.append((to, form + low, root, attrs + (up[1:],), weight + w))
            else:
                todo.append((to, form + low, root + up, attrs, weight + w))
    return out


def check(all_entries, nlp, path):
    """Have the engine read the file, and compare what it knows."""
    with tempfile.TemporaryDirectory() as tmp:
        att = os.path.join(tmp, "back.att")
        nlp_morph(nlp, path, att)
        got = listed(att)
        guess = os.path.join(tmp, "back-guess.att")
        fst = Transducer(guess) if os.path.exists(guess) else None
    wrong = set(all_entries.items()) ^ set(got.items())
    print("  read back: %d readings, %d wrong %s" % (len(got), len(wrong), sorted(wrong)[:4]))
    if fst:
        check_guesser(all_entries, fst)
    return not wrong


def check_guesser(all_entries, fst):
    """How good are the guesses, on words whose readings we know?"""
    want = collections.defaultdict(set)
    for form, root, attrs in all_entries:
        want[form].add((root, attrs[0]))
    kinds = collections.defaultdict(lambda: [0, 0])
    guessed = 0
    some = sorted(want)[::10]           # Enough to tell.
    for w in some:
        got = {(r, a[0]) for r, a in fst.lookup(w)}
        guessed += bool(got)
        for kind in {pos for _, pos in got}:
            kinds[kind][0] += 1
            kinds[kind][1] += any(g in want[w] for g in got if g[1] == kind)
    print("  guesser: a guess for %d words of %d" % (guessed, len(some)))
    for kind, (n, ok) in sorted(kinds.items()):
        print("    %-9s %7d words, right root and part of speech for %d%%" % (kind, n, 100 * ok // n))


def main():
    arg = argparse.ArgumentParser(description="Make the *-morph.kbb files.")
    arg.add_argument("languages", nargs="*", help="pt, es, en; all of them if none is given")
    arg.add_argument("--nlp", required=True, help="the engine, 5.1.0 or later")
    arg.add_argument("--stems", help="its data/words/en-stems.txt, for English")
    arg.add_argument("--check", action="store_true", help="only check the files that are there")
    args = arg.parse_args()
    good = True
    for lang in args.languages or ["pt", "es", "en"]:
        if lang == "en" and not args.stems:
            arg.error("English needs --stems")
        name = {"pt": "Portuguese", "es": "Spanish", "en": "English"}[lang]
        path = os.path.join(LANGUAGES, name, lang + "-morph.kbb")
        all_entries = english(args.stems) if lang == "en" else {"pt": portuguese, "es": spanish}[lang]()
        if not args.check:
            make(lang, all_entries, args.nlp, path)
        good = check(all_entries, args.nlp, path) and good
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
