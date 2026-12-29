[← Help Contents](index.md) | [📘 NLP++ Textbook](NLP++_Textbook.md)

# Transducers

A finite-state transducer (FST) is a finite-state machine (FSM) that connects each form of a word with its root and features. One small file can cover every form of thousands of verbs. It works both ways: it analyzes *cantaram*, and it makes *cantaram* from *cantar*. It can also guess at words nobody listed. Use one when a dictionary with every form would be too big, or can't be complete.

An analyzer can use two kinds of file:

| File | Written |
|---|---|
| **-morph.kbb** (engine 5.1.0) | By hand, in VS Code. See [Morphology Files](Morphology_Files.md). |
| **.att** (engine 5.0.0) | By another program, foma or HFST. See [below](#att-files-from-other-programs). |

They do the same once loaded. Unless you already have an **.att** file, use a **-morph.kbb**.

## Using one

Put the file in the analyzer's **kb/user** folder. That is all. The tokenizer (**dicttok** or **dicttokz**) tries it on every word that the dictionary gives no part of speech.

A word it knows gets:

- Its [readings](readings.md), so [reading](reading.md), [keepreadings](keepreadings.md) and the others work on it.
- The part-of-speech variables, such as "verb", and "pos num".
- Every other attribute that all of its readings share, such as "root".

The dictionary comes first. If it gives the word a part of speech, the transducers are not used. If its entry says something else, such as `acre state=1`, the word keeps that and gets readings as well, but no guesses.

From code, [morph](morph.md) analyzes any word, and [inflect](inflect.md) makes a form from a root.

## Ready-made files

The VisualText files have one for each of three languages:

| File | Words | Under |
|---|---|---|
| **languages/Portuguese/pt-morph.kbb** | 905,570 | GNU GPL, version 3 |
| **languages/Spanish/es-morph.kbb** | 556,426 | LGPL for Linguistic Resources |
| **languages/English/en-morph.kbb** | 173,716 | MIT License |

Copy one to the analyzer's **kb/user**. It adds about half a second to the start of the analyzer.

The Portuguese and Spanish files are made from the FreeLing dictionaries. Check that their licenses suit you before you distribute an analyzer that includes one.

All three use the same names, so one rule can serve several languages:

| Attribute | Values |
|---|---|
| **pos** | noun, verb, adj, adv, pro, det, prep, conj, int and others |
| **root** | The dictionary form |
| **number**, **person** | singular, plural; 1, 2, 3 |
| **gender** | masculine, feminine, common (Portuguese and Spanish) |
| **tense** | present, past; also imperfect, future, conditional, and pluperfect in Portuguese |
| **mood** | subjunctive, imperative. The indicative has none. |
| **vform** | inf, ger, pastpart; in English also base, past, pres3sg; in Portuguese also persinf |

This pass lists the words that can be verbs, each with its root, its tense, and 1 if it is a guess:

```
@NODES _ROOT

@POST
L("r") = findreading(N(1),"pos=verb");
"output.txt" << N("$text",1) << " " << strval(L("r"),"root")
  << " " << strval(L("r"),"tense") << " " << numval(L("r"),"guess") << "\n";

@RULES
_xNIL <- _xALPHA [reading="pos=verb"] @@
```

With **pt-morph.kbb** and the text *As casas falam. Ela instagramou.* it writes:

```
casas casar present 0
falam falar present 0
instagramou instagramar past 1
```

*Casas* is here because it can be a form of *casar*, to marry. It also has a noun reading, with the root *casa*. Use [keepreadings](keepreadings.md) or [dropreadings](dropreadings.md) to choose between them from context.

What differs between the languages:

- **Portuguese** marks special forms. **clitic=1** is a verb as written before *-lo* or *-la*, such as *cantamo*. **negative=1** is the command after *não* for *tu* and *vós*, such as *cantes*: [inflect](inflect.md) gives *canta* unless you ask for it. **degree=diminutive** is a word like *casinha*, **degree=superlative** one like *altíssimo*, and **degree=augmentative** one like *golaço*. It is the only one of the three that guesses at unknown words. From engine 5.1.1 it doesn't guess at a word with a capital letter, unless it ends in *-mente*, as most of them are names. To allow it, change **guess=lower** to **guess=1** in your copy. Adverbs in *-mente* are listed for every adjective of the file, so a few of them are words nobody uses.
- **English** has no comparatives: *better* isn't linked to *good*. Where a word has two forms, [inflect](inflect.md) gives the usual American one: *burned*, *traveled*, *aquariums*. For *lie* that is *lay* and *lain*, not *lied*. [inflections](inflections.md) gives the others too.

If the analyzer also has a dictionary that gives parts of speech, such as **pt-full.dict**, the words in it don't get readings from here.

To correct one of these files, edit your copy. The words are in alphabetical order after the classes.

## .att files from other programs

**foma** and **HFST** are free programs for writing transducers. They have rules for how sounds change, which suits languages with long chains of suffixes, such as Turkish. The engine reads the AT&T text format, which both can write. This foma file covers two forms of three Portuguese verbs:

```
define Verb {fal} | {cant} | {trabalh};
define Ending [{ar} "+pos=verb" "+tense=present" "+person=1" "+number=plural" .x. {amos}]
            | [{ar} "+pos=verb" "+tense=present" "+person=3" "+number=plural" .x. {am}];
regex Verb Ending;
write att pt-verbs.att
```

The upper side, left of **.x.**, is the analysis. The lower side is the word. Run it with:

```
foma -f pt-verbs.foma
```

For *cantam* the analysis is `cantar+pos=verb+tense=present+person=3+number=plural`. Letters make up the root. A tag, in double quotes, is one attribute with a **+** in front. That becomes the reading:

```
pos=verb root=cantar tense=present person=3 number=plural
```

### Tags in another style

Many existing transducers use tags such as **+V** or **\<vblex\>**. Translate them in a file with the same name ending in **.tags**, here **pt-verbs.tags**:

```
# tag   attributes
+V      pos=verb
+Pres   tense=present
+3P     person=3 number=plural
+Cap
```

A tag with nothing after it, like **+Cap**, is left out of the readings. If a tag isn't listed, the engine reports it and doesn't use the transducer.

### Guessing

Name a transducer with **-guess** at the end, such as **pt-verbs-guess.att**, and it is tried only when the dictionary has nothing on the word and no other transducer knows it. Its readings have **guess=1**. This one takes any stem of two letters or more:

```
define Stem [? - "+pos=verb" - "+tense=present" - "+number=plural"]^>1;
regex Stem [{ar} "+pos=verb" "+tense=present" "+number=plural" .x. {am}];
write att pt-verbs-guess.att
```

**?** is any letter. The tags have to be taken out of it, as they are symbols too.

A guess is often wrong: this one turns any unknown word that ends in *am* into a verb. In a rule, `_xALPHA [reading="pos=verb guess=1"]` finds the guesses. A path with the tag **+guess=lower** is not tried on a word that has a capital letter (engine 5.1.1), which leaves out most names. Its reading has **guess=1** too.

### Remarks on .att files

- Weights put a word's readings in order, lowest first. A reading has its weight as the attribute **weight** if it isn't 0 (engine 5.1.2). See [Weights](Morphology_Files.md#weights). Use [fltval](fltval.md) for one that isn't a whole number.
- Flag diacritics are not supported. Remove them before exporting, with **eliminate flags** in foma or **hfst-eliminate-flags**.
- A file with a mistake is reported when the analyzer starts, with the line that is wrong, and isn't used at all.
- To edit one in VS Code, [convert it](Morphology_Files.md#converting-to-and-from-att) to a **-morph.kbb**.

## Remarks

- If several transducers know a word, it gets the readings of all of them.
- A compiled analyzer reads these files when it runs, so deploy them with it, in **kb/user**.

## See Also

[Morphology Files](Morphology_Files.md), [morph](morph.md), [inflect](inflect.md), [inflections](inflections.md), [readings](readings.md), [reading](reading.md)
