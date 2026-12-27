# -*- coding: utf-8 -*-
"""
gen_pt_verbs.py -- conjugate Portuguese verbs from the rules of the grammar
and write them as a VisualText dictionary.

    python python/gen_pt_verbs.py languages/Portuguese/pt-verbs-extra.txt

reads one infinitive per line (lines starting with # are comments) and
writes, next to it, pt-verbs-extra.dict and pt-verbs-extra.kbb in the format
of pt-full: every form of every verb, with one reading per meaning.

    pos=v, inf=1                                        the infinitive
    pos=v, raiz=<infinitive>, pes=1|2|3, num=s|p, tem=<tense>
    pos=v, raiz=<infinitive>, num=s|p, gen=m|f, tem=part
    pos=v, raiz=<infinitive>, tem=ger

    tem  p    presente do indicativo         pp   pretérito perfeito
         pi   pretérito imperfeito           pmp  pretérito mais-que-perfeito
         fps  futuro do presente             fpt  futuro do pretérito
         ps   presente do subjuntivo         pis  pretérito imperfeito do subj.
         fs   futuro do subjuntivo           ip   infinitivo pessoal
         ia   imperativo (affirmative; and the negative 2nd persons)
         ger  gerúndio                       part particípio

The forms are Brazilian Portuguese after the 2009 spelling agreement
(cantamos in the preterite, leem, voo).  Everything here comes from the
rules of conjugation: the regular endings, the spelling changes they cause,
the stem-changing classes and the paradigms of the irregular verbs, written
by hand.  No dictionary is read.

The verb list and this script are MIT, like the rest of the repository.

Forms pt-full already has.  Each form is one concept in a .kbb and one
word in a .dict, and when two files in kb/user define the same word the
engine keeps one file's entry and drops the other's: the verb readings,
or pt-full's noun and adjective readings, would be lost.  So when
pt-full.kbb and pt-full.dict sit next to the verb list, a form that
pt-full.kbb already has is not written to the extra files: its missing
readings are added to its pt-full.kbb entry instead (numbered after the
ones it has), and a "pos=v" line to pt-full.dict if it has none.  Running
the script again adds nothing new.  pt-full stays under its own licence
(see THIRD-PARTY-NOTICES.md).

Usage as a module:  conjugate("cantar") -> {form: [reading, ...]}
"""
import os
import sys

PERSONS = [("1", "s"), ("2", "s"), ("3", "s"), ("1", "p"), ("2", "p"), ("3", "p")]

ENDINGS = {
    "ar": {
        "p": "o as a amos ais am", "pp": "ei aste ou amos astes aram",
        "pi": "ava avas ava ávamos áveis avam",
        "pmp": "ara aras ara áramos áreis aram",
        "ps": "e es e emos eis em",
        "pis": "asse asses asse ássemos ásseis assem",
        "ger": "ando", "part": "ado",
    },
    "er": {
        "p": "o es e emos eis em", "pp": "i este eu emos estes eram",
        "pi": "ia ias ia íamos íeis iam",
        "pmp": "era eras era êramos êreis eram",
        "ps": "a as a amos ais am",
        "pis": "esse esses esse êssemos êsseis essem",
        "ger": "endo", "part": "ido",
    },
    "ir": {
        "p": "o es e imos is em", "pp": "i iste iu imos istes iram",
        "pi": "ia ias ia íamos íeis iam",
        "pmp": "ira iras ira íramos íreis iram",
        "ps": "a as a amos ais am",
        "pis": "isse isses isse íssemos ísseis issem",
        "ger": "indo", "part": "ido",
    },
}
FUTURE = "ei ás á emos eis ão"
CONDITIONAL = "ia ias ia íamos íeis iam"
PERSONAL_INF = " es  mos des em"          # added to the infinitive

# --- stem-changing classes (hand-written lists) ---------------------------
# -ir verbs with "e" in the last syllable of the stem change e > i in the
# 1st singular present and the whole present subjunctive (servir: sirvo,
# sirva).  These keep the "e":
E_KEEPS = {"emergir", "imergir", "submergir", "reemergir", "exigir"}
# e > i also in the 2nd and 3rd singular and 3rd plural (agrido, agrides)
E_I_STRONG = {"agredir", "progredir", "regredir", "transgredir", "prevenir",
              "denegrir", "premir", "acupremir"}
# o > u also in the 2nd and 3rd singular and 3rd plural (pulo, pules)
O_U_STRONG = {"polir", "despolir", "expolir", "sortir", "engolir"}
# a stressed "i" or "u" of the stem in hiatus takes an accent: reúno, proíbo,
# saúdo.  Spelling does not tell saudar from causar, hence the list.
HIATUS_ACCENT = set("""reunir proibir coibir saudar ajuizar desajuizar amiudar
    esmiuçar esmiudar enraizar desenraizar arruinar abaular faiscar balaustrar
    embaular desembaular ensaudar""".split())
# -guir and -quir verbs whose "u" is pronounced: arguo, arguis
U_SOUNDED = {"arguir", "redarguir"}
# o > u in the 1st singular present and the subjunctive (durmo, durma);
# every -cobrir verb too (descubro)
O_U = {"dormir", "tossir"}
# u > o in the 2nd and 3rd singular and the 3rd plural (sobes, sobe, sobem)
U_O = {"subir", "sacudir", "fugir", "acudir", "consumir", "cuspir", "bulir",
       "entupir", "sumir", "escapulir", "desentupir"}
# -iar verbs conjugated like -ear (odiar: odeio)
IAR_EI = {"mediar", "intermediar", "ansiar", "remediar", "incendiar", "odiar"}

IRREGULAR_PARTICIPLE = {"abrir": "aberto", "cobrir": "coberto",
                        "escrever": "escrito", "pagar": "pago",
                        "ganhar": "ganho", "gastar": "gasto"}


def words(s):
    return s.split(" ")


# --- irregular verbs: the whole paradigm ----------------------------------
# For each base: the present, the preterite, the imperfect (if irregular),
# the future stem, the present subjunctive, the imperative (2s, 2p), the
# strong preterite stem ("fize-ram") and its stressed form ("fizé-ramos"),
# the gerund and the participle.  "-" marks a form the verb lacks.
IRREGULAR = {
    "ser": dict(p="sou és é somos sois são", pp="fui foste foi fomos fostes foram",
                pi="era eras era éramos éreis eram", ps="seja sejas seja sejamos sejais sejam",
                ia2="sê sede", strong=("fo", "fô"), part="sido"),
    "estar": dict(p="estou estás está estamos estais estão",
                  pp="estive estiveste esteve estivemos estivestes estiveram",
                  ps="esteja estejas esteja estejamos estejais estejam", ia2="está estai",
                  strong=("estive", "estivé"), part="estado"),
    "ir": dict(p="vou vais vai vamos ides vão", pp="fui foste foi fomos fostes foram",
               ps="vá vás vá vamos vades vão", ia2="vai ide", strong=("fo", "fô"), part="ido"),
    "ter": dict(p="tenho tens tem temos tendes têm",
                pp="tive tiveste teve tivemos tivestes tiveram",
                pi="tinha tinhas tinha tínhamos tínheis tinham",
                ps="tenha tenhas tenha tenhamos tenhais tenham", ia2="tem tende",
                strong=("tive", "tivé"), part="tido"),
    "haver": dict(p="hei hás há havemos haveis hão",
                  pp="houve houveste houve houvemos houvestes houveram",
                  ps="haja hajas haja hajamos hajais hajam", ia2="há havei",
                  strong=("houve", "houvé"), part="havido"),
    "vir": dict(p="venho vens vem vimos vindes vêm",
                pp="vim vieste veio viemos viestes vieram",
                pi="vinha vinhas vinha vínhamos vínheis vinham",
                ps="venha venhas venha venhamos venhais venham", ia2="vem vinde",
                strong=("vie", "vié"), ger="vindo", part="vindo"),
    "ver": dict(p="vejo vês vê vemos vedes veem", pp="vi viste viu vimos vistes viram",
                ps="veja vejas veja vejamos vejais vejam", ia2="vê vede",
                strong=("vi", "ví"), part="visto"),
    "pôr": dict(p="ponho pões põe pomos pondes põem",
                pp="pus puseste pôs pusemos pusestes puseram",
                pi="punha punhas punha púnhamos púnheis punham",
                ps="ponha ponhas ponha ponhamos ponhais ponham", ia2="põe ponde",
                strong=("puse", "pusé"), ger="pondo", part="posto", future="por"),
    "fazer": dict(p="faço fazes faz fazemos fazeis fazem",
                  pp="fiz fizeste fez fizemos fizestes fizeram",
                  ps="faça faças faça façamos façais façam", ia2="faz fazei",
                  strong=("fize", "fizé"), part="feito", future="far"),
    "dizer": dict(p="digo dizes diz dizemos dizeis dizem",
                  pp="disse disseste disse dissemos dissestes disseram",
                  ps="diga digas diga digamos digais digam", ia2="diz dizei",
                  strong=("disse", "dissé"), part="dito", future="dir"),
    "trazer": dict(p="trago trazes traz trazemos trazeis trazem",
                   pp="trouxe trouxeste trouxe trouxemos trouxestes trouxeram",
                   ps="traga tragas traga tragamos tragais tragam", ia2="traz trazei",
                   strong=("trouxe", "trouxé"), future="trar"),
    "dar": dict(p="dou dás dá damos dais dão", pp="dei deste deu demos destes deram",
                ps="dê dês dê demos deis deem", ia2="dá dai", strong=("de", "dé")),
    "saber": dict(p="sei sabes sabe sabemos sabeis sabem",
                  pp="soube soubeste soube soubemos soubestes souberam",
                  ps="saiba saibas saiba saibamos saibais saibam", ia2="sabe sabei",
                  strong=("soube", "soubé")),
    "caber": dict(p="caibo cabes cabe cabemos cabeis cabem",
                  pp="coube coubeste coube coubemos coubestes couberam",
                  ps="caiba caibas caiba caibamos caibais caibam", ia2="cabe cabei",
                  strong=("coube", "coubé")),
    "poder": dict(p="posso podes pode podemos podeis podem",
                  pp="pude pudeste pôde pudemos pudestes puderam",
                  ps="possa possas possa possamos possais possam", ia2="pode podei",
                  strong=("pude", "pudé")),
    "querer": dict(p="quero queres quer queremos quereis querem",
                   pp="quis quiseste quis quisemos quisestes quiseram",
                   ps="queira queiras queira queiramos queirais queiram", ia2="quer querei",
                   strong=("quise", "quisé")),
    "requerer": dict(p="requeiro requeres requer requeremos requereis requerem",
                     ps="requeira requeiras requeira requeiramos requeirais requeiram",
                     ia2="requer requerei"),
    "ler": dict(p="leio lês lê lemos ledes leem", pp="li leste leu lemos lestes leram",
                ps="leia leias leia leiamos leiais leiam", ia2="lê lede",
                strong=("le", "lê")),
    "crer": dict(p="creio crês crê cremos credes creem", pp="cri creste creu cremos crestes creram",
                 ps="creia creias creia creiamos creiais creiam", ia2="crê crede",
                 strong=("cre", "crê")),
    "rir": dict(p="rio ris ri rimos rides riem", pp="ri riste riu rimos ristes riram",
                ps="ria rias ria riamos riais riam", ia2="ri ride", strong=("ri", "rí")),
    "valer": dict(p="valho vales vale valemos valeis valem",
                  ps="valha valhas valha valhamos valhais valham"),
    "medir": dict(p="meço medes mede medimos medis medem",
                  ps="meça meças meça meçamos meçais meçam"),
    "pedir": dict(p="peço pedes pede pedimos pedis pedem",
                  ps="peça peças peça peçamos peçais peçam"),
    "ouvir": dict(p="ouço ouves ouve ouvimos ouvis ouvem",
                  ps="ouça ouças ouça ouçamos ouçais ouçam"),
    "perder": dict(p="perco perdes perde perdemos perdeis perdem",
                   ps="perca percas perca percamos percais percam"),
    "prover": dict(p="provejo provês provê provemos provedes proveem",
                   ps="proveja provejas proveja provejamos provejais provejam",
                   ia2="provê provede"),
    "reaver": dict(p="- - - reavemos reaveis -", ps="- - - - - -",
                   pp="reouve reouveste reouve reouvemos reouvestes reouveram",
                   ia2="- reavei", strong=("reouve", "reouvé")),
}

# Compounds of the irregular bases, written by hand: a prefix alone is not
# enough (dever is not de + ver, abrir is not ab + rir, servir is not ser +
# vir).  Every -por, -fazer and -dizer verb is a compound and needs no entry.
COMPOUNDS = {
    "ter": "abster ater conter deter entreter manter obter reter suster desater",
    "vir": "advir avir contravir convir desavir desconvir devir intervir obvir provir sobrevir",
    "ver": "antever circunver entrever prever rever telever",
    "ler": "reler tresler",
    "crer": "descrer",
    "rir": "sorrir",
    "valer": "desvaler equivaler",
    "pedir": "despedir desimpedir expedir impedir reexpedir",
    "medir": "comedir",
    "trazer": "retrazer",
    "saber": "dessaber ressaber",
    "caber": "descaber",
    "querer": "bem-querer desquerer malquerer",
    "ouvir": "entreouvir",
}


def accent_hiatus(ending):
    """A stressed "i" in hiatus after a vowel takes an accent (saí, possuímos)."""
    changes = [("issemos", "íssemos"), ("isseis", "ísseis"), ("isse", "ísse"),
               ("iramos", "íramos"), ("ireis", "íreis"), ("ira", "íra"),
               ("istes", "ístes"), ("iste", "íste"), ("imos", "ímos"),
               ("ido", "ído"), ("ia", "ía"), ("ie", "íe")]
    if ending in ("i", "is", "ires", "irem"):
        return "í" + ending[1:]
    for a, b in changes:
        if ending.startswith(a):
            return b + ending[len(a):]
    return ending


def spell(stem, ending, conj):
    """The spelling changes an ending brings to the stem (ficar: fiquei,
    pagar: paguei, começar: comecei; vencer: venço, fugir: fujo, seguir:
    sigo)."""
    if not ending:
        return stem
    c = ending[0]
    if conj == "ar" and c in "eéê":
        for a, b in (("ç", "c"), ("c", "qu"), ("g", "gu")):
            if stem.endswith(a):
                return stem[:-len(a)] + b + ending
    if conj in ("er", "ir") and c in "aoáó" and not stem.endswith("argu"):
        for a, b in (("gu", "g"), ("qu", "c"), ("c", "ç"), ("g", "j")):
            if stem.endswith(a):
                return stem[:-len(a)] + b + ending
    return stem + ending


def replace_last(stem, old, new):
    i = stem.rfind(old)
    return stem if i < 0 else stem[:i] + new + stem[i + 1:]


def accent_stem(stem):
    """Accent the last i or u of the stem: reun > reún."""
    for j in range(len(stem) - 1, -1, -1):
        if stem[j] in "iu":
            return stem[:j] + {"i": "í", "u": "ú"}[stem[j]] + stem[j + 1:]
    return stem


def e_to_i(stem):
    """An -ir verb with "e" in the last syllable of the stem: servir, sentir,
    seguir, vestir, refletir, preferir."""
    vowels = [ch for ch in stem if ch in "aeiouáéíóúâêôãõ"]
    if not vowels or vowels[-1] != "e":
        return False
    return stem.rstrip("u").endswith(("eg", "ent", "erv", "est", "et", "er",
                                      "ert", "erg", "ed", "esp", "el",
                                      "ens", "erd"))


def regular(inf):
    """{(tense, i): form}, i = 0..5 the person; None for ger and part."""
    conj = "er" if inf.endswith("ôr") else inf[-2:]
    f = ENDINGS[conj]
    stem = inf[:-2]
    out = {}
    # a vowel in hiatus before the ending (sair, roer, possuir); after g and
    # q the "u" does not count (seguir, extorquir), except in arguir
    hiatus = (conj in ("ir", "er") and stem[-1:] in "aeiouáéó"
              and not (stem.endswith(("gu", "qu")) and inf not in U_SOUNDED))
    for tense in ("p", "pp", "pi", "pmp", "ps", "pis"):
        for i, ending in enumerate(words(f[tense])):
            s = stem
            if hiatus and conj == "ir":
                if tense == "p" and i == 1:
                    ending = "is"
                elif tense == "p" and i == 2:
                    ending = "i"
                elif tense == "p" and i == 5:
                    ending = "em"
                elif not (tense == "pp" and i == 2):
                    ending = accent_hiatus(ending)
                if stem.endswith("a") and ending[:1] in "aoá":     # saio, saia
                    ending = "i" + ending
            elif hiatus and conj == "er":                         # roo, róis, rói
                if tense == "p" and i == 1:
                    s, ending = stem[:-1] + "ó", "is"
                elif tense == "p" and i == 2:
                    s, ending = stem[:-1] + "ó", "i"
                elif tense == "pi" or (tense == "pp" and i == 0):
                    ending = accent_hiatus(ending)
            out[(tense, i)] = spell(s, ending, conj)
    plain = inf.replace("ôr", "or")
    for i, ending in enumerate(words(FUTURE)):
        out[("fps", i)] = plain + ending
    for i, ending in enumerate(words(CONDITIONAL)):
        out[("fpt", i)] = plain + ending
    for i, ending in enumerate(PERSONAL_INF.split(" ")):
        b = plain
        if hiatus and conj == "ir" and ending in ("es", "em"):
            b = b[:-2] + "í" + b[-1]
        out[("fs", i)] = out[("ip", i)] = b + ending
    out[("ger", None)] = stem + f["ger"]
    part = stem + (accent_hiatus(f["part"]) if hiatus else f["part"])
    for base, p in IRREGULAR_PARTICIPLE.items():
        # and the compounds: reaberto, redescoberto, reescrito
        if inf == base or (base in ("abrir", "cobrir", "escrever") and inf.endswith(base)):
            part = inf[:-len(base)] + p
    if inf.endswith("screver"):                                  # descrito
        part = inf[:-len("screver")] + "scrito"
    out[("part", None)] = part
    # imperative 2s and 2p: the present without its -s
    out[("ia", 1)] = out[("p", 1)][:-1]
    out[("ia", 4)] = out[("p", 4)][:-1]
    if hiatus and conj == "ir":
        out[("ia", 4)] = stem + "í"
    return out


def change_stem(inf, out):
    """The classes that change the vowel of the stem."""
    conj = inf[-2:]
    stem = inf[:-2]
    stressed = (0, 1, 2, 5)

    def redo(tense, i, new_stem):
        out[(tense, i)] = spell(new_stem, words(ENDINGS[conj][tense])[i], conj)

    if inf in HIATUS_ACCENT:
        s2 = accent_stem(stem)
        for tense in ("p", "ps"):
            for i in stressed:
                redo(tense, i, s2)
        out[("ia", 1)] = out[("p", 1)][:-1]
    if inf.endswith(("construir", "destruir")):     # constróis, constrói, constroem
        s2 = stem[:-1] + "o"
        out[("p", 1)], out[("p", 2)], out[("p", 5)] = s2[:-1] + "óis", s2[:-1] + "ói", s2 + "em"
        out[("ia", 1)] = s2[:-1] + "ói"
    if conj == "ir" and stem.endswith("uz"):        # produz, traduz, luz
        out[("p", 2)] = stem
        out[("ia", 1)] = stem
    if inf.endswith("ear") or inf in IAR_EI:        # passeio, odeio
        s2 = (stem[:-1] + "e" if inf in IAR_EI else stem) + "i"
        for tense in ("p", "ps"):
            for i in stressed:
                out[(tense, i)] = s2 + out[(tense, i)][len(stem):]
        out[("ia", 1)] = out[("p", 1)][:-1]
    if conj == "ir" and inf in O_U_STRONG:
        s2 = replace_last(stem, "o", "u")
        for i in stressed:
            redo("p", i, s2)
        for i in range(6):
            redo("ps", i, s2)
        out[("ia", 1)] = out[("p", 1)][:-1]
    elif conj == "ir" and (inf in O_U or inf.endswith("cobrir")):
        s2 = replace_last(stem, "o", "u")
        redo("p", 0, s2)
        for i in range(6):
            redo("ps", i, s2)
    if conj == "ir" and inf in U_O:
        s2 = replace_last(stem, "u", "o")
        for i in (1, 2, 5):
            redo("p", i, s2)
        out[("ia", 1)] = out[("p", 1)][:-1]
    if conj == "ir" and inf not in E_KEEPS and (inf in E_I_STRONG or e_to_i(stem)):
        s2 = replace_last(stem, "e", "i")
        redo("p", 0, s2)
        for i in range(6):
            redo("ps", i, s2)
        if inf in E_I_STRONG:
            for i in (1, 2, 5):
                redo("p", i, s2)
            out[("ia", 1)] = out[("p", 1)][:-1]


def irregular(base, prefix=""):
    d = IRREGULAR[base]
    plain = base.replace("ô", "o")
    inf = prefix + (plain if prefix else base)
    # the regular paradigm is only a mould: the irregular parts overwrite it
    out = regular("poer" if base == "pôr" else base)
    for tense in ("p", "pp", "pi", "ps"):
        if tense in d:
            for i, w in enumerate(words(d[tense])):
                out[(tense, i)] = w
    if "strong" in d:
        a, b = d["strong"]
        for i, e in enumerate(["ra", "ras", "ra", "ramos", "reis", "ram"]):
            out[("pmp", i)] = (b if i in (3, 4) else a) + e
        for i, e in enumerate(["sse", "sses", "sse", "ssemos", "sseis", "ssem"]):
            out[("pis", i)] = (b if i in (3, 4) else a) + e
        for i, e in enumerate(["r", "res", "r", "rmos", "rdes", "rem"]):
            out[("fs", i)] = a + e
    future = d.get("future", plain)
    for i, e in enumerate(words(FUTURE)):
        out[("fps", i)] = future + e
    for i, e in enumerate(words(CONDITIONAL)):
        out[("fpt", i)] = future + e
    for i, e in enumerate(PERSONAL_INF.split(" ")):
        out[("ip", i)] = plain + e
    out[("ger", None)] = d.get("ger", plain[:-1] + "ndo")
    if "part" in d:
        out[("part", None)] = d["part"]
    ia2 = words(d["ia2"]) if "ia2" in d else [out[("p", 1)][:-1], out[("p", 4)][:-1]]
    out[("ia", 1)], out[("ia", 4)] = ia2
    out = {k: v for k, v in out.items() if v != "-"}
    if prefix:
        joined = {}
        for k, v in out.items():
            w = prefix + v
            # compounds of ter and vir: retém, convéns; pôr loses its accent
            if base in ("ter", "vir"):
                w = {"tem": prefix + "tém", "tens": prefix + "téns",
                     "vem": prefix + "vém", "vens": prefix + "véns"}.get(v, w)
            if base == "pôr" and v == "pôr":
                w = prefix + "por"
            joined[k] = w
        out = joined
    return out, inf


def split_compound(inf):
    """(base, prefix) if the verb is an irregular base or a compound of one."""
    if inf in IRREGULAR:
        return inf, ""
    for base, members in COMPOUNDS.items():
        if inf in members.split():
            return base, inf[:-len(base)]
    for base in ("pôr", "fazer", "dizer"):          # compor, satisfazer, bendizer
        b = base.replace("ô", "o")
        if inf.endswith(b) and len(inf) > len(b):
            return base, inf[:-len(b)]
    return None, None


def conjugate(inf):
    base, prefix = split_compound(inf)
    if base:
        out, inf = irregular(base, prefix)
    else:
        out = regular(inf)
        change_stem(inf, out)
    # imperative 3s, 1p, 3p: the subjunctive
    for i in (2, 3, 5):
        if ("ps", i) in out:
            out[("ia", i)] = out[("ps", i)]
    readings = {}

    def add(form, reading):
        if form and reading not in readings.setdefault(form, []):
            readings[form].append(reading)

    add(inf, {"pos": "v", "inf": "1"})
    for (tense, i), form in out.items():
        if tense == "part":
            s = form[:-1]
            for e, g, n in (("o", "m", "s"), ("a", "f", "s"), ("os", "m", "p"), ("as", "f", "p")):
                add(s + e, {"pos": "v", "raiz": inf, "num": n, "gen": g, "tem": "part"})
        elif tense == "ger":
            add(form, {"pos": "v", "raiz": inf, "tem": "ger"})
        else:
            pes, num = PERSONS[i]
            add(form, {"pos": "v", "raiz": inf, "pes": pes, "num": num, "tem": tense})
    for i in (1, 4):                                  # não cantes, não canteis
        if ("ps", i) in out:
            pes, num = PERSONS[i]
            add(out[("ps", i)], {"pos": "v", "raiz": inf, "pes": pes, "num": num, "tem": "ia"})
    return readings


def reading_text(r):
    return ", ".join("%s=%s" % kv for kv in r.items())


def fold_into_full(folder, forms):
    """Add the readings of the forms pt-full already has to pt-full.kbb and
    pt-full.dict in folder.  Returns the set of those forms."""
    kbb = os.path.join(folder, "pt-full.kbb")
    dic = os.path.join(folder, "pt-full.dict")
    if not (os.path.exists(kbb) and os.path.exists(dic)):
        return set()
    with open(kbb, encoding="utf-8") as f:
        lines = f.read().split("\n")
    out, shared, added = [], set(), 0
    i = 0
    while i < len(lines):
        line = lines[i]
        out.append(line)
        i += 1
        if not (line.startswith("  ") and not line.startswith("   ") and line.endswith(":")):
            continue
        w = line[2:-1]
        have = []
        while i < len(lines) and lines[i].startswith("    "):
            have.append(lines[i].strip().partition(": ")[2])
            out.append(lines[i])
            i += 1
        if w not in forms:
            continue
        shared.add(w)
        n = len(have)
        for r in forms[w]:
            t = reading_text(r)
            if t not in have:
                n += 1
                out.append("    m%02d: %s" % (n, t))
                added += 1
    if added:
        with open(kbb, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(out))
    with open(dic, encoding="utf-8") as f:
        lines = f.read().split("\n")
    has_v = set(l[:-6] for l in lines if l.endswith(" pos=v"))
    out, dadded = [], 0
    for i, line in enumerate(lines):
        out.append(line)
        w = line.partition(" ")[0]
        if line.startswith("#") or w not in shared or w in has_v:
            continue
        if i + 1 < len(lines) and lines[i + 1].partition(" ")[0] == w:
            continue    # add it after the word's last line
        out.append(w + " pos=v")
        has_v.add(w)
        dadded += 1
    if dadded:
        with open(dic, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(out))
    print("pt-full: %d readings added to %s, %d pos=v lines to %s" % (added, kbb, dadded, dic))
    return shared


def main(listfile):
    verbs = []
    for line in open(listfile, encoding="utf-8"):
        w = line.strip()
        if w and not w.startswith("#"):
            verbs.append(w)
    forms = {}
    for v in verbs:
        for form, readings in conjugate(v).items():
            for r in readings:
                if r not in forms.setdefault(form, []):
                    forms[form].append(r)
    folded = fold_into_full(os.path.dirname(os.path.abspath(listfile)), forms)
    for w in folded:
        del forms[w]
    order = sorted(forms, key=lambda w: w.encode("utf-8"))
    base = os.path.splitext(listfile)[0]
    title = "# Portuguese verbs conjugated by python/gen_pt_verbs.py from %s (MIT)\n" % os.path.basename(listfile)
    with open(base + ".dict", "w", encoding="utf-8", newline="\n") as f:
        f.write(title)
        for w in order:
            f.write("%s pos=v\n" % w)
    with open(base + ".kbb", "w", encoding="utf-8", newline="\n") as f:
        f.write(title)
        f.write("dictionary\n")
        for w in order:
            f.write("  %s:\n" % w)
            for n, r in enumerate(forms[w], 1):
                f.write("    m%02d: %s\n" % (n, reading_text(r)))
    print("%d verbs, %d forms -> %s.dict, %s.kbb" % (len(verbs), len(order), base, base))
    if folded:
        print("%d forms pt-full already has were folded into it instead" % len(folded))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
