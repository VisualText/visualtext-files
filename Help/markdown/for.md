[← Help Contents](index.md) | [📘 NLP++ Textbook](NLP++_Textbook.md)

# for

A loop that keeps its start, test and step on one line, as in C and C++. It needs engine 5.1.7 or later.

The syntax is:

for (init; test; step)

statement or block

*init* runs once, before the loop. *test* is checked before each turn, and the loop ends when it is zero or empty. *step* runs after each turn.

This prints 0 to 9:

```
for (L("i") = 0; L("i") < 10; L("i")++) {
    "output.txt" << L("i") << "\n";
}
```

Any of the three parts can be left out, but both semicolons must stay. With no test, the loop runs until a [break](break.md) or a return ends it:

```
for (;;) {
    if (++L("i") > 10) break;
}
```

## The usual NLP++ loops

Most NLP++ loops walk a list. With **for**, the step that moves to the next item can't be forgotten at the end of the block, and [continue](continue.md) doesn't skip it.

The children of a concept:

```
for (L("con") = down(L("parent")); L("con"); L("con") = next(L("con"))) {
    "output.txt" << conceptname(L("con")) << "\n";
}
```

The children of a parse tree node:

```
for (L("node") = pndown(L("parent")); L("node"); L("node") = pnnext(L("node"))) {
    "output.txt" << pnvar(L("node"),"$text") << "\n";
}
```

The attributes of a concept:

```
for (L("attr") = findattrs(L("con")); L("attr"); L("attr") = nextattr(L("attr"))) {
    "output.txt" << attrname(L("attr")) << "\n";
}
```

The values of an attribute:

```
for (L("val") = findvals(L("con"),"attr"); L("val"); L("val") = nextval(L("val"))) {
    "output.txt" << getstrval(L("val")) << "\n";
}
```

If the block removes the current item, get the next one first. Use a [while](while.md) loop for that, because the step runs after the block.

## Notes

**for** is a keyword in code only. In a rule, `for` still matches the word *for*. A user-defined function can't be named `for`.

## See Also

[while](while.md), [break](break.md), [continue](continue.md), [Statements and Blocks](NLP_PP_Stuff/Statements_and_blocks.md)
