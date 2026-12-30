[← Help Contents](index.md) | [📘 NLP++ Textbook](NLP++_Textbook.md)

# _xPUNCT

## Purpose

Match a punctuation token.

## Remarks

Signs such as `$`, `€`, `+` and `©` are punctuation tokens too. From 5.1.6, so are arrows, math signs and bullets (`⇒`, `≤`, `●`), which were emoji tokens before.

## Example

```
@RULES

_word <- _xALPHA _xPUNCT @@
```

## See Also

[_ALPHA](_xALPHA.md), [Special Rule Elements](NLP_PP_Stuff/Special_rule_elements.md)
