[← Help Contents](index.md) | [📘 NLP++ Textbook](NLP++_Textbook.md)

# reading, allreadings

## Purpose

Match a word by one of its readings. A reading is one complete analysis of a word: its part of speech, root and features together. *leaves* has two: the plural of *leaf*, and a form of the verb *leave*.

## Syntax

On a rule element:

```
_xALPHA [reading="condition"]
_xALPHA [allreadings="condition"]
```

In a @PRE region:

```
<fromRuleEltNumber,toRuleEltNumber>reading(condition);
<fromRuleEltNumber,toRuleEltNumber>allreadings(condition);
```

```
condition - type: string
```

## Returns

**reading** succeeds if one single reading has every value in the condition.

**allreadings** succeeds if every reading of the word has every value in the condition, that is, if there is no doubt.

Both fail for a node with no readings.

## Remarks

The condition is one string of attribute=value pairs, written like a line of a **.dict** file without the word. Put a value that contains blanks in double quotes.

A word has readings if its **.dict** file has a **.kbb** file of the same name with an entry for the word, as **en-full.dict** and **en-full.kbb** do:

```
  leaves:
    m01: pos=noun root=leaf number=plural
    m02: pos=verb root=leave vform=pres3sg tense=present
```

Readings that an earlier pass ruled out with [keepreadings](keepreadings.md) or [dropreadings](dropreadings.md) don't count.

To test an ordinary node variable that happens to be named "reading", use [vareq](vareq.md).

**NEW 4.3.0**

## Example

```
# In "He leaves the leaves", this matches the first "leaves" and prints "leave".

@NODES _ROOT

@POST

L("r") = findreading(N(2),"pos=verb");
"output.txt" << strval(L("r"),"root") << "\n";

@RULES

_xNIL <- _xWILD [one match=(he she it)] _xALPHA [reading="pos=verb vform=pres3sg"] @@
```

## See Also

[readings](readings.md), [findreading](findreading.md), [keepreadings](keepreadings.md), [dropreadings](dropreadings.md), [vareq](vareq.md), [PRE Actions](NLP_PP_Stuff/AT-PRE_Actions.md)
