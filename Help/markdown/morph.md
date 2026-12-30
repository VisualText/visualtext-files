[← Help Contents](index.md) | [📘 NLP++ Textbook](NLP++_Textbook.md)

# morph

## Purpose

Analyze a word with the analyzer's [transducers](Transducers.md).

## Syntax

```
returnedArray = morph(word)
returnedArray = morph(word,transducer)
```

```
returnedArray - type: array of knowledge base concepts

word - type: string

transducer - type: string. The name of one transducer, without .kbb or .att, such as "pt-morph"
```

## Returns

An array of the word's readings, as [readings](readings.md) gives for a node. The array is empty if no transducer knows the word.

## Remarks

The tokenizer already uses the transducers on words that the dictionary gives no part of speech. **morph** is for the other cases, as it doesn't look in the dictionary. For example, it gives the verb readings of a word that the dictionary has only as a noun.

Transducers that guess (see [Transducers](Transducers.md)) are used only if no other knows the word, or if you name one. The endings that guess in a [morphology file](Morphology_Files.md#guessing) are a transducer of their own: those of **pt-morph.kbb** are "pt-morph-guess". Endings with **guess=lower** give nothing for a word that has a capital letter: use [strtolower](strtolower.md) to have it guessed anyway.

A reading that is a second choice has the attribute **weight** (engine 5.1.4). See [Weights](Morphology_Files.md#weights).

To go the other way, from a root to a form, use [inflect](inflect.md).

Naming a transducer that isn't there is an error.

**NEW 5.0.0**

## Example

```
# Give every word what the transducers know, whatever the dictionary says.

@NODES _ROOT

@POST

L("r") = morph(N("$text",1));
if (L("r")[0])
    "output.txt" << N("$text",1) << ": " << strval(L("r")[0],"root") << "\n";

@RULES

_xNIL <- _xALPHA @@
```

## See Also

[Transducers](Transducers.md), [inflect](inflect.md), [readings](readings.md), [strval](strval.md)
