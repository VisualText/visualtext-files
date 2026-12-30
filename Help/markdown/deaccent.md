[← Help Contents](index.md) | [📘 NLP++ Textbook](NLP++_Textbook.md)

# deaccent

## Purpose

Convert string to remove accented characters.

## Syntax

```
returnedString = deaccent(string)
```

```
returnedString - type: str

string - type: str
```

## Returns

String with accented characters converted to non-accented variants.

## Remarks

From 5.1.5, accents are taken off every Latin, Greek and Cyrillic letter, including accents written as separate characters: `Łódź` becomes `Lodz`, and `бо́г` becomes `бог`. Before, only the letters of Western European languages were converted.

A letter that its alphabet counts as a letter of its own is kept. Russian `ё` becomes `е`, but `й` stays `й`. The marks of other scripts, such as Hindi and Thai vowel signs, are not accents and stay too.

## Example

```
@CODE
G("out") = deaccent("café résumé");
"output.txt" << G("out") << "\n";
# writes: cafe resume
@@CODE
```

## See Also

[String Functions](Table_of_String_Functions.md)
