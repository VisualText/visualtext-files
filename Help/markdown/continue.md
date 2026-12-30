[← Help Contents](index.md) | [📘 NLP++ Textbook](NLP++_Textbook.md)

# continue

Skips the rest of this turn of the loop and goes on with the next one. It needs engine 5.1.7 or later.

The syntax is:

continue;

This prints only the child nodes that are words:

```
for (L("node") = pndown(L("parent")); L("node"); L("node") = pnnext(L("node"))) {
    if (pntype(L("node")) != "alpha") continue;
    "output.txt" << pnvar(L("node"),"$text") << "\n";
}
```

## Notes

In a [for](for.md) loop, **continue** still runs the step, so the loop moves on. In a [while](while.md) loop it goes straight to the test. If the code that moves to the next item is at the end of the block, **continue** skips it and the loop never ends.

**continue** acts only on the innermost loop. Outside a loop it is an error. A loop around a function call doesn't count.

**continue** is a keyword in code only. In a rule, `continue` still matches the word *continue*. A user-defined function can't be named `continue`.

## See Also

[break](break.md), [for](for.md), [while](while.md)
