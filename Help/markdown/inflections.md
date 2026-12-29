[← Help Contents](index.md) | [📘 NLP++ Textbook](NLP++_Textbook.md)

# inflections

## Purpose

Make all the forms of a word that fit a condition, with the analyzer's [transducers](Transducers.md).

## Syntax

```
returnedArray = inflections(root,condition)
returnedArray = inflections(root,condition,transducer)
```

```
returnedArray - type: array of strings

root - type: string. The dictionary form, such as "cantar"

condition - type: string

transducer - type: string. The name of one transducer, without .kbb or .att
```

## Returns

An array of the forms, best first, each one once. The array is empty if there are none.

## Remarks

The condition and the order are as for [inflect](inflect.md). An empty condition, `""`, gives every form of the root, as for searching a text for a word in any form.

To leave out second choices, such as *childes* beside *children*, add **weight=0** to the condition (engine 5.1.2). That is for writing. Many of the forms it leaves out are ordinary words, so don't use it for a search. See [Weights](Morphology_Files.md#weights).

**NEW 5.1.0**

## Example

With **en-morph.kbb** in **kb/user**:

```
@CODE

L("forms") = inflections("sing","pos=verb");
L("i") = 0;
while (L("i") < arraylength(L("forms")))
    {
    "output.txt" << L("forms")[L("i")] << "\n";
    L("i")++;
    }

@@CODE
```

Output:

```
singing
sung
sing
sang
sings
```

## See Also

[inflect](inflect.md), [morph](morph.md), [Transducers](Transducers.md), [Morphology Files](Morphology_Files.md)
