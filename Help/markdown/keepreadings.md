[← Help Contents](index.md) | [📘 NLP++ Textbook](NLP++_Textbook.md)

# keepreadings

## Purpose

Keep the readings of a word that fit a condition, and rule out the others.

## Syntax

```
returnedNumber = keepreadings(node,condition)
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
# After a pronoun, "leaves" is a verb.

@NODES _ROOT

@POST

keepreadings(N(2),"pos=verb");

@RULES

_xNIL <- _xWILD [one match=(he she it)] _xALPHA [reading="pos=verb"] @@
```

## See Also

[reading](reading.md), [readings](readings.md), [findreading](findreading.md), [dropreadings](dropreadings.md)
