[← Help Contents](index.md) | [📘 NLP++ Textbook](NLP++_Textbook.md)

# Morphology Files

A morphology file describes how the words of a language change: *cantar* has *canto*, *cantei*, *cantam*. You list each root once and say which set of endings it takes. The engine then knows every form. It analyzes them in a text, and makes them with [inflect](inflect.md).

It is a **.kbb** file, so you can write and correct it in VS Code.

**NEW 5.1.0**

## Which kind of file to use

| Words | File |
|---|---|
| Don't change, or you need only a few forms: names, terms, *and*, *with* | A dictionary, **.dict** |
| Change in regular ways: verbs, nouns, adjectives | A morphology file, **-morph.kbb** |
| Facts about things, not forms of words | A knowledge base, any other **.kbb** |

There are ready-made morphology files for Portuguese, Spanish and English. See [Transducers](Transducers.md#ready-made-files).

## A complete example

Save this as **my-morph.kbb** in the analyzer's **kb/user** folder. The name has to end in **-morph.kbb**, and the first line has to be **morphology**:

```
morphology
  classes
    verb-ar: pos=verb root=-ar
      m01: end=-ar vform=inf
      m02: end=-o tense=present person=1 number=singular
      m03: end=-am tense=present person=3 number=plural
      m04: end=-ei tense=past person=1 number=singular
    verb-car: like=verb-ar root=-car
      m01: end=-quei tense=past person=1 number=singular
    noun-a: pos=noun root=-
      m01: end=- number=singular
      m02: end=-s number=plural
  words
    casa: class=noun-a
    casar: class=verb-ar
    ficar: class=verb-car
    ir: pos=verb
      m01: form=vou tense=present person=1 number=singular
      m02: form=fui tense=past person=1 number=singular
```

This pass lists the [readings](readings.md) of every word:

```
@NODES _ROOT

@POST
L("r") = readings(N(1));
L("i") = 0;
while (L("c") = L("r")[L("i")])
    {
    "output.txt" << N("$text",1) << ": " << strval(L("c"),"pos")
      << " " << strval(L("c"),"root") << " " << strval(L("c"),"tense") << "\n";
    L("i")++;
    }

@RULES
_xNIL <- _xALPHA @@
```

For the text *Casam. Fiquei. Vou.* it writes:

```
Casam: verb casar present
Fiquei: verb ficar past
Vou: verb ir present
```

## Classes

A class is a set of endings that many words share.

- **root=-ar** is the end of the root that the endings replace. *casar* without *-ar* is *cas*, so **end=-ei** makes *casei*. With **root=-** nothing is taken off, and **end=-** adds nothing.
- Attributes on the class line go into every reading. Those on a line below go only into that one.
- The names **m01**, **m02** can be anything, but must differ within a class.
- Two forms with the same attributes are two lines. The first is the one that [inflect](inflect.md) gives.

**like=** takes the endings of another class, so that you write only what is different. Above, *verb-car* is like *verb-ar*, but a *c* turns into *qu* before *e*. If the new **root=** is longer, the extra letters go before the inherited endings, which is why *verb-car* still makes *fico*. A line replaces the inherited ones that have the same attributes. To remove a form that the words don't have, write **end=none**:

```
    noun-mass: like=noun-a
      m01: end=none number=plural
```

## Words

- A word can have several classes: `cantar: class=verb-ar class=noun-r`.
- Other attributes on the line go into all of the word's readings: `gato: class=noun-o animal=1`.
- **form=** gives a whole form. An irregular word such as *ir* is a list of them, with no class.
- With a class as well, a **form=** line replaces the class's form with the same attributes. So a word with one odd form takes one extra line, and **form=none** removes a form.

## Guessing

Add **guess=1** to an ending, and it is also tried on words that nothing else knows:

```
      m04: end=-ei tense=past person=1 number=singular guess=1
```

*Instagramei* then gets the root *instagramar*, and its reading has **guess=1**. There must be at least two letters before the ending. Mark only endings that say what a word is. Many other words end in *-o*, so it is a bad one to guess by.

Write **guess=lower** instead, and the ending is not tried on a word that has a capital letter (engine 5.1.1; before that it is the same as **guess=1**). In many languages such an unknown word is nearly always a name: *Fernando* is not a form of a verb *fernar*. Use **guess=1** for an ending that says enough even at the start of a sentence, and in a language like German, which writes every noun with a capital. The reading has **guess=1** either way.

A class can be there only for guessing, with no words that use it.

## Weights

**weight=1** on a line puts that form or reading after those with less weight, which is 0 if you don't give one. The ready-made English file has *childes* that way, so that *children* comes first.

Since engine 5.1.4, the reading of such a form has the attribute **weight**. A weight of 0 is not written on a reading, but a condition can ask for it:

```
L("all") = inflections("child","number=plural");             # children, childes
L("best") = inflections("child","number=plural weight=0");   # children
```

It works wherever a condition does, as in `_xALPHA [reading="pos=verb weight=0"]`. In engine 5.1.1 and earlier, **weight=0** fits nothing.

**weight=1** says that another form with the same meaning is preferred. It doesn't say that a form is rare or wrong. *Childes* is a mistake, but *burnt* is good English, and the Spanish file has all the *-se* subjunctives that way: *cantase* after *cantara*. So use **weight=0** to choose words to write. Don't use it to search a text, or ordinary words will be missed.

The weight is not put on the word's node, as other attributes are when all the readings agree. Get it from the reading, with `numval(findreading(N(1),"pos=verb"),"weight")`.

## Mistakes

A line with a mistake is reported when the analyzer starts, with its number. It is left out, and the rest of the file is used:

```
[Error: ...\kb\user\my-morph.kbb, line 15: no class verb-er]
```

## Converting to and from .att

Other programs, such as **foma** and **HFST**, use **.att** files. The engine converts them both ways:

```
nlp -MORPH my-morph.kbb my-morph.att
nlp -MORPH my-morph.att my-morph.kbb
```

- To **.kbb**: the engine finds the sets of endings that several words share, and makes classes of them with names such as *verb-ar-2*. A word whose set no other word has gets **form=** lines. A transducer that accepts endless words, as one that guesses does, can't be converted.
- To **.att**: endings with **guess=1** go to a second file, here **my-morph-guess.att**.

## Remarks

- The file isn't loaded into the knowledge base, so [findconcept](findconcept.md) doesn't find its words. Use [morph](morph.md).
- A file with such a name whose first line isn't **morphology** loads as an ordinary knowledge base file. So does every such file in an engine older than 5.1.0.
- Comments, with **#** or between **/\*** and **\*/**, work as in other **.kbb** files.

## See Also

[Transducers](Transducers.md), [inflect](inflect.md), [morph](morph.md), [readings](readings.md)
