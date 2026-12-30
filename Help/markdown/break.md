[← Help Contents](index.md) | [📘 NLP++ Textbook](NLP++_Textbook.md)

# break

Ends the loop it is in. It needs engine 5.1.7 or later.

The syntax is:

break;

This finds the first child node that has the text "stop":

```
for (L("node") = pndown(L("parent")); L("node"); L("node") = pnnext(L("node"))) {
    if (pnvar(L("node"),"$text") == "stop") break;
}
```

After the loop, `L("node")` is that node, or empty if there is none.

## Notes

**break** ends only the innermost [for](for.md) or [while](while.md) loop. The loop around it goes on.

Outside a loop it is an error. A loop around a function call doesn't count: a function can't break its caller's loop.

**break** is a keyword in code only. In a rule, `break` still matches the word *break*. A user-defined function can't be named `break`.

## See Also

[continue](continue.md), [for](for.md), [while](while.md)
