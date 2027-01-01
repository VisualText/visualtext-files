[← Help Contents](../index.md) | [📘 NLP++ Textbook](../NLP++_Textbook.md)

# Variables

There are two broad classes of variables in NLP++:

- **general variables**

- **parse tree node variables**

**Global variables **and** local variables** are the only general class implemented to date. Globals are referenced by the special **G** function.  Local variables are denoted by **L**, and currently specify parameter lists and appear within user-defined NLP++ function definitions in the @DECL region.

**Parse tree node variables**, or **node variables** for short, are attached to particular nodes in the parse tree, and serve to decorate the tree with semantic information. The special functions **N**, **X**, and **S** refer to parse tree nodes in the context of a matched rule.

The special NLP++ functions that reference variables are tabulated below:

| **VARIABLE** | **DESCRIPTION** |
| --- | --- |
| **G(varname)** | Global variable. |
| **S(varname)** | Variable belonging to the **suggested** concept of a rule. |
| **X(varname [,num])** | Variable belonging to the ***num***th **context** node starting at the root of the parse tree. Usually used to refer to the ***num***th node of the @PATH select list. With @NODES, the preferred form is X(varname). |
| N(varname [,num]) | Variable belonging to a **node** that matched the ***num***th element of a rule phrase. |
| **L****(varname])** | Local variable, specifies user-defined NLP++ function parameters and appears in function body. |
|   |   |

The shorthand notations **N(varname)** and **X(varname)** refer to the last element of the phrase and the last context node, respectively. The former is convenient for rules that have only one element in their phrase. The latter is convenient when using the @NODES selector. **N(varname, 0)** and** X(varname, 0)** have the identical meaning.

There is no notion of a local variable or pointer, at this time. **S** variables are often used as an idiom for local variables (the difference is that they "hang around" if a new node is suggested by the current rule).

| **Note**: Variable names must be quoted. E.g., N("unknown word", 2). [Dot notation](#dot-notation) needs quotes only around some names: N2.pos, N2."unknown word" |
| --- |

**WARNING:** **X(varname,num)** does **NOT** refer to the **num**th member of a @NODES list. That list is not a path in the parse tree. We recommend using **X(varname)** with @NODES, to avoid "blindly" traversing down the parse tree. Using X(varname,2), for example, implies that you know what the nodes immediately below the root are. Such a use should be clearly documented.

## Special Variable Names

To get useful information from the parse tree and other sources when analyzing a text, some special variable names have been provided. All start with a dollar sign (**$**). No such variable names are usable with suggested (**S**) variables, at present.

Note the following about using special variables:

1. Special variable names must be quoted, e.g., N("$text", 2), except in [dot notation](#dot-notation), e.g., N2.$text.

1. You should not assign to or create your own "dollar" variables. NLP++ reserves all variable names that start with a dollar sign.

1. The $uppercase, $lowercase, $cap, and $unknown differ from the analogous PRE Actions in that they all traverse down to the "leafiest" node they can find, in order to perform their check. The corresponding PRE Actions only chain down if the [s] flag is present in the associated phrase element(s). Also, the $ variables are not stopped by a [base] attribute in a node.

See[Special NLP++ Variables](Special_Variables.md) for a listing of the special variables.

## Dot Notation

From NLP++ engine 5.2.0, a variable can also be written with a dot. Both notations name the same variable, and a pass file can use both.

| **DOT NOTATION** | **SAME AS** |
| --- | --- |
| `L.con` | `L("con")` |
| `G.count` | `G("count")` |
| `S.pos` | `S("pos")` |
| `N.pos` | `N("pos")` |
| `N2.pos` | `N("pos", 2)` |
| `X3.name` | `X("name", 3)` |
| `N2.$text` | `N("$text", 2)` |
| `N2` | `N(2)`, the node itself |
| `G.list[0]` | `G("list")[0]` |
| `L."from value"` | `L("from value")` |
| `N2."from value"` | `N("from value", 2)` |

For example:

```nlp
@DECL
total(L.price, L.count) {
	L.sum = 0;
	while (L.count > 0) {
		L.sum = L.sum + L.price;
		L.count--;
	}
	return L.sum;
}

@POST
	S.text = N2.$text;
	S."word count" = N3.count;
	single();
@RULES
_price <- _currency _number _unit @@
```

Note the following about dot notation:

1. A name needs quotes unless it is a single word of letters, digits and underscores that doesn't start with a digit. A special variable, such as `$text`, needs none.

1. An underscore is not a space: `L.from_value` and `L."from value"` are different variables.

1. Only **N** and **X** take a number. `L2.con`, `G2.con` and `S2.con` are syntax errors, and so is `N(2).pos`.

1. There is no space between the dot and the name.

1. Functions that take the name of a variable still take a string: [pnvar](../pnvar.md)`(N2, "pos")`.

1. Engines before 5.2.0 report dot notation as a syntax error.

### Converting an Analyzer

In the VS Code extension, right-click the analyzer in the Analyzers view and choose **Convert Variables to Dot Notation**. It rewrites the variables in all the analyzer's pass files. It needs engine 5.2.0 or later.

To convert many analyzers at once, use the command line:

```
npm install -g nlpplus-language-server
nlpplus-convert-variables C:\analyzers
nlpplus-convert-variables C:\analyzers --write
```

The first run only shows what would change, in every analyzer under the folder. With `--write` it changes the files.

The conversion changes how variables are written, never their names, and leaves strings, comments and rules alone. The converted analyzer does exactly what it did before.

## Misspelled Variables

A variable that was never set has no value, and using it is not an error. So a misspelled name gives a wrong answer without a message. When an analyzer is loaded, the engine looks for these and writes a warning in `logs/make_ana.log` (engine 5.3.0). With `-DEV` the warning is also on the console:

```
[Warning: G.cuont is read but never set in this analyzer. Did you mean G.count?]
```

**G** variables are checked over the whole analyzer and **L** variables within their pass file. **N**, **S** and **X** variables are not checked, because dictionaries set them too. A warning never changes what the analyzer does, so you can ignore one for a variable that you leave unset on purpose.

## Special Node References

**N**, **X**, and **S** can, in addition to referring to a node's variables, refer to the node itself. Thus **N**(2) refers to the first node that matched element 2 of the matched rule. **N**() and **N**(0) refer to the last rule element's (first or only) node. Similarly, **X**(2) refers to the second context node in the @PATH dominating the current rule. **S**() refers to the suggested concept.

## Variable Types

NLP++ is a *loosely typed* language.  The same variable can be assigned an integer in one statement and a string in the next.  Type is determined by usage -- there are no type declarations for variables.

**G**("tmp") = 123;

**G**("tmp") = "abc";

Variables can take multiple values, in which case they are called **arrays**.  Each value in an array can be of an arbitrary data type:

**G**("tmp")[0] = 123;

**G**("tmp")[1] = "abc";

See the [Data Types](Variable_types.md) topic for more details about arrays and other data types.

## See Also

[Code Syntax](Code_Syntax.md)

[Tokens](Tokens.md)

[Data Types](Variable_types.md)

[Special Variables](Special_Variables.md)

[Functions and Actions](Functions_and_Actions.md)

[Operators and Expressions](Operators_and_Expressions.md)

[Statements and Blocks](Statements_and_blocks.md)
