[← Help Contents](index.md) | [📘 NLP++ Textbook](NLP++_Textbook.md)

# inflect

## Purpose

Make a form of a word from its root, with the analyzer's [transducers](Transducers.md): the past of *go*, the plural of *child*.

## Syntax

```
returnedString = inflect(root,condition)
returnedString = inflect(root,condition,transducer)
```

```
returnedString - type: string

root - type: string. The dictionary form, such as "cantar"

condition - type: string

transducer - type: string. The name of one transducer, without .kbb or .att
```

## Returns

The form that fits the condition best, or 0 if there is none.

## Remarks

The condition is written as for [findreading](findreading.md): one string of attribute=value pairs. The names and values are those of the transducer. The [ready-made files](Transducers.md#ready-made-files) list theirs.

The condition can be partial. If several forms fit, the best is the one with:

1. the fewest attributes that you didn't ask for,
2. then the lowest weight,
3. then the first place in the file.

So `"tense=present person=1 number=singular"` gives *canto*, not the subjunctive *cante*, which has a mood you didn't ask for. To get all the forms that fit, use [inflections](inflections.md).

Add **weight=0** to the condition to get only a preferred form, or **weight=1** to get a second choice (engine 5.1.2). See [Weights](Morphology_Files.md#weights).

The root is tried as written, then in lowercase. The form comes back as the transducer has it. Use [strtotitle](strtotitle.md) or [strtoupper](strtoupper.md) to change its case.

For a root that no transducer has, the result is 0. To allow a guess, add **guess=1** to the condition. That works only if a transducer guesses, as the Portuguese one does.

**inflect** doesn't look in the dictionary, and it takes one word, not a phrase. Naming a transducer that isn't there is an error.

**NEW 5.1.0**

## Example

With **en-morph.kbb** and **pt-morph.kbb** in **kb/user**:

```
@CODE

"output.txt" << inflect("go","tense=past") << "\n";
"output.txt" << inflect("child","number=plural") << "\n";
"output.txt" << inflect("cantar","pos=verb tense=past person=3 number=plural") << "\n";
"output.txt" << inflect("instagramar","tense=past person=3 number=singular guess=1") << "\n";

@@CODE
```

Output:

```
went
children
cantaram
instagramou
```

To put a word of the text in another form, take the root from its reading:

```
# Write every verb in the past.

@NODES _ROOT

@POST

L("r") = findreading(N(1),"pos=verb");
"output.txt" << N("$text",1) << ": " << inflect(strval(L("r"),"root"),"pos=verb tense=past") << "\n";

@RULES

_xNIL <- _xALPHA [reading="pos=verb"] @@
```

## See Also

[inflections](inflections.md), [morph](morph.md), [Transducers](Transducers.md), [Morphology Files](Morphology_Files.md), [stem](stem.md)
