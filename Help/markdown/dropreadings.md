[← Help Contents](index.md) | [📘 NLP++ Textbook](NLP++_Textbook.md)

# dropreadings

## Purpose

Rule out the readings of a word that fit a condition, and keep the others.

## Syntax

```
returnedNumber = dropreadings(node,condition)
```

```
returnedNumber - type: int

node - type: parse tree node, such as N(1)

condition - type: string
```

## Returns

The number of readings left.

If no reading would be left, nothing changes and the function returns 0.

## Remarks

The condition is one string of attribute=value pairs, written like a line of a **.dict** file without the word. Put a value that contains blanks in double quotes.

The change applies to this node only, not to other occurrences of the word. Later passes see the readings that are left: [reading](reading.md), [readings](readings.md) and [findreading](findreading.md) all use them.

Part-of-speech variables that the tokenizer set, such as "noun" and "verb", are removed if no remaining reading has them, and "pos num" is updated.

**NEW 4.3.0**

## Example

```
# Right after "the", "leaves" is not a verb.

@NODES _ROOT

@POST

dropreadings(N(2),"pos=verb");

@RULES

_xNIL <- the _xALPHA [reading="pos=verb"] @@
```

## See Also

[reading](reading.md), [readings](readings.md), [findreading](findreading.md), [keepreadings](keepreadings.md)
