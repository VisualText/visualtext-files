[← Help Contents](index.md) | [📘 NLP++ Textbook](NLP++_Textbook.md)

# stem

## Purpose

Compute a stem for nouns and verbs.

## Syntax

```
returnedString = stem(word)
```

```
returnedString - type: str

word- type: str
```

## Returns

Returns a lowercase string.  If no stem is computed, returns the given string.

## Remarks

Stems English nouns and verbs only: plurals, and verb forms such as **-s**, **-ed** and **-ing**. The given string should be a valid English word, up to 30 characters. A word the engine doesn't know is returned unchanged.

Since engine 4.3.0, **stem** also handles:

- doubled letters and dropped e's: `running` gives `run`, `hoping` gives `hope`
- irregular forms: `went` gives `go`, `children` gives `child`
- words that only look inflected: `sing`, `seed` and `news` are returned unchanged

**stem** isn't told the part of speech. A form that is just as often a word of its own, such as `ground` or `rose`, is returned unchanged. To get a stem by part of speech, look the word up in a dictionary or knowledge base that has roots, such as `en-lemmas.kbb`.

The irregular forms are in the engine's `data/words/en-stems.txt`, one `word stem` pair per line, and can be edited there.

## Example

```
@CODE

G("stem") = stem("lounging");

@@CODE
```

## See Also

[inflect](inflect.md), [suffix](suffix.md), [strendswith](strendswith.md), [strstartswith](strstartswith.md), [String Functions](Table_of_String_Functions.md)
