[← Help Contents](index.md) | [📘 NLP++ Textbook](NLP++_Textbook.md)

# dejunk

## Purpose

Convert string to remove accented and extended ASCII/ANSI characters.

## Syntax

```
returnedString = dejunk(string)
```

```
returnedString - type: str

string - type: str
```

## Returns

String with characters converted to non-accented variants or to question marks if no ASCII/ANSI equivalent is readily apparent.  This function helps clean up "junk" for things like XML readers that break on control characters.  Some chars replaced with question mark ('?'), quote chars, and so on.

## Remarks

From 5.1.5, `dejunk` works on whole characters:

- Accents are removed as in [deaccent](deaccent.md).
- Curly quotes, dashes, `…` and special spaces become `"`, `'`, `-`, `...` and a plain space. Digits of other scripts become 0 to 9.
- Other signs, such as `№` and `©`, become `?`.
- **Letters of other alphabets are kept**, so the result can still hold characters outside ASCII.

Before, each byte was converted on its own, which turned any text outside ASCII into garbage.

## Example

```
@CODE
G("out") = dejunk("smart "quotes" and dashes");
"output.txt" << G("out") << "\n";
# non-simple-ASCII chars are replaced or removed
@@CODE
```

## See Also

[String Functions](Table_of_String_Functions.md)
