[← Help Contents](index.md) | [📘 NLP++ Textbook](NLP++_Textbook.md)

# _xALPHA

## Purpose

Match an alphabetic token, including accented and other extended ANSI chars.

## Remarks

From 5.1.3, an accent, vowel sign or tone mark written as a character of its own is part of its word, so `бо́г` and Hindi and Thai words are one token. From 5.1.5, so are the invisible joiners inside Persian and Sinhala words.

Each Chinese character is a token of its own. Thai, Lao, Khmer and Burmese are written without spaces, so a whole phrase is one token.

## Example

```
@RULES

_word <- _xALPHA @@
```

## See Also

[_xCAP](_xCAP.md), [_xNUM](_xNUM.md), [_xCTRL](_xCTRL.md), [Special Rule Elements](NLP_PP_Stuff/Special_rule_elements.md)
