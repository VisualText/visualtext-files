[← Help Contents](index.md) | [📘 NLP++ Textbook](NLP++_Textbook.md)

# findreading

## Purpose

Get the first reading of a word that fits a condition.

## Syntax

```
returnedConcept = findreading(node,condition)
```

```
returnedConcept - type: knowledge base concept

node - type: parse tree node, such as N(1)

condition - type: string
```

## Returns

The first [reading](reading.md) that has every value in the condition, or 0 if there is none.

## Remarks

The condition is one string of attribute=value pairs, written like a line of a **.dict** file without the word. Put a value that contains blanks in double quotes.

**weight=0** also fits a reading that has no weight (engine 5.1.4). See [Weights](Morphology_Files.md#weights).

**NEW 4.3.0**

## Example

```
# Store the verb's root on the node: "leave" for the word "leaves".

@NODES _ROOT

@POST

N("stem",1) = strval(findreading(N(1),"pos=verb"),"root");

@RULES

_xNIL <- _xALPHA [reading="pos=verb root=leave"] @@
```

## See Also

[reading](reading.md), [readings](readings.md), [keepreadings](keepreadings.md), [dropreadings](dropreadings.md), [strval](strval.md)
