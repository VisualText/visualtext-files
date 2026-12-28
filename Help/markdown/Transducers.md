[← Help Contents](index.md) | [📘 NLP++ Textbook](NLP++_Textbook.md)

# Transducers

A finite-state transducer (FST) is a finite-state machine (FSM) that analyzes words by their form. From one small file it can give the root, tense, person and number of every form of thousands of verbs. It can also guess at words nobody listed. Use one when a dictionary with every form would be too big, or can't be complete.

**NEW 5.0.0**

## Using one

Put the transducer, a file ending in **.att**, in the analyzer's **kb/user** folder. That is all. The tokenizer (**dicttok** or **dicttokz**) tries it on every word that the dictionary gives no part of speech.

A word it knows gets:

- Its [readings](readings.md), so [reading](reading.md), [keepreadings](keepreadings.md) and the others work on it.
- The part-of-speech variables, such as "verb", and "pos num".
- Every other attribute that all of its readings share, such as "root".

The dictionary comes first. If it gives the word a part of speech, the transducers are not used. If its entry says something else, such as `acre state=1`, the word keeps that and gets readings as well, but no guesses.

To get what the transducers say about any word, call [morph](morph.md).

## A ready-made one: Portuguese

The VisualText files have a transducer for Portuguese, in **languages/Portuguese**:

- **pt-morph.att** knows 905,570 words, in 3 MB. For each it gives the root and part of speech, with gender, number, person, tense and mood where they apply.
- **pt-morph-guess.att** guesses at other words by their ending. It is optional.

Copy one or both to the analyzer's **kb/user**. This pass then lists the words that can be verbs, each with its root, its tense, and 1 if it is a guess:

```
@NODES _ROOT

@POST
L("r") = findreading(N(1),"pos=verb");
"output.txt" << N("$text",1) << " " << strval(L("r"),"root")
  << " " << strval(L("r"),"tense") << " " << numval(L("r"),"guess") << "\n";

@RULES
_xNIL <- _xALPHA [reading="pos=verb"] @@
```

For the text *As casas falam. Ela instagramou.* it writes:

```
casas casar present 0
falam falar present 0
instagramou instagramar past 1
```

*Casas* is here because it can be a form of *casar*, to marry. It also has a noun reading, with the root *casa*. Use [keepreadings](keepreadings.md) or [dropreadings](dropreadings.md) to choose between them from context.

Three marks tell special forms from ordinary ones. **clitic=1** is a verb as written before *-lo* or *-la*, such as *cantamo*. **degree=diminutive** is a word like *casinha*, and **degree=superlative** one like *altíssimo*.

If the analyzer also has a Portuguese dictionary that gives parts of speech, such as **pt-full.dict**, the words in it don't get readings from the transducer.

**pt-morph.att** is made from the FreeLing dictionary and is under the GNU General Public License, version 3. Check that this suits you before you distribute an analyzer that includes it. The script that makes it, **python/gen_pt_fst.py**, is a starting point for other languages.

## Writing one

A transducer is written and compiled with a separate, free program: **foma** or **HFST**. The engine reads the AT&T text format, which both can write. This foma file covers two forms of three Portuguese verbs:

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

## Tags in another style

Many existing transducers use tags such as **+V** or **\<vblex\>**. Translate them in a file with the same name ending in **.tags**, here **pt-verbs.tags**:

```
# tag   attributes
+V      pos=verb
+Pres   tense=present
+3P     person=3 number=plural
+Cap
```

A tag with nothing after it, like **+Cap**, is left out of the readings. If a tag isn't listed, the engine reports it and doesn't use the transducer.

## Guessing

Name a transducer with **-guess** at the end, such as **pt-verbs-guess.att**, and it is tried only when the dictionary has nothing on the word and no other transducer knows it. Its readings have **guess=1**. This one takes any stem of two letters or more:

```
define Stem [? - "+pos=verb" - "+tense=present" - "+number=plural"]^>1;
regex Stem [{ar} "+pos=verb" "+tense=present" "+number=plural" .x. {am}];
write att pt-verbs-guess.att
```

**?** is any letter. The tags have to be taken out of it, as they are symbols too.

A guess is often wrong: this one turns any unknown word that ends in *am* into a verb. In a rule, `_xALPHA [reading="pos=verb guess=1"]` finds the guesses.

## Remarks

- If several transducers know a word, it gets the readings of all of them.
- Weights put a word's readings in order, lowest first.
- Flag diacritics are not supported. Remove them before exporting, with **eliminate flags** in foma or **hfst-eliminate-flags**.
- A transducer that can't be used is reported when the analyzer starts, with the line that is wrong.
- A compiled analyzer reads its **.att** and **.tags** files when it runs, so deploy them with it, in **kb/user**.

## See Also

[morph](morph.md), [readings](readings.md), [reading](reading.md)
