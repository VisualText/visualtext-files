[← Help Contents](index.md) | [📘 NLP++ Textbook](NLP++_Textbook.md)

# readings

## Purpose

Get the readings of a word: its complete analyses, each with its own part of speech, root and features.

## Syntax

```
returnedArray = readings(node)
```

```
returnedArray - type: array of knowledge base concepts

node - type: parse tree node, such as N(1)
```

## Returns

An array of knowledge base concepts, in dictionary order. The array is empty if the node has no readings.

## Remarks

Read a reading's attributes with [strval](strval.md) and [numval](numval.md). Readings are shared by every occurrence of the word, so don't change their attributes.

A word has readings if its **.dict** file has a **.kbb** file of the same name with an entry for the word, as **en-full.dict** and **en-full.kbb** do:

```
  leaves:
    m01: pos=noun root=leaf number=plural
    m02: pos=verb root=leave vform=pres3sg tense=present
```

A node that a rule builds has no readings of its own. To pass them up from a word:

```
S("readings") = readings(N(1));
```

**NEW 4.3.0**

A word analyzed by a [transducer](Transducers.md) has readings too (engine 4.4.0).

## Example

```
# For "leaves", prints: noun leaf, verb leave,

@NODES _ROOT

@POST

L("r") = readings(N(1));
L("i") = 0;
while (L("c") = L("r")[L("i")])
    {
    "output.txt" << strval(L("c"),"pos") << " " << strval(L("c"),"root") << ", ";
    L("i")++;
    }

@RULES

_xNIL <- _xALPHA @@
```

## See Also

[reading](reading.md), [findreading](findreading.md), [keepreadings](keepreadings.md), [dropreadings](dropreadings.md)
