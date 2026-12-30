[← Help Contents](../index.md) | [📘 NLP++ Textbook](../NLP++_Textbook.md)

# Code Syntax

NLP++ code syntax is similar to C or C++ code. Further topics within the Code Syntax section elaborate the tokens, data types, variables, operators, functions, actions, expressions, statements, arrays, and other constructs of the language.

An interesting feature of NLP++ is that variables are named by strings and not by identifiers. `L("con")` can also be written `L.con`: see [dot notation](About_NLP++_Variables.md#dot-notation). You can primarily refer to variables with the G(), X(), N(), and S() special functions, which refer to a global, context, node, and suggested node variable respectively.  Some functions take variable names as arguments, e.g., [pnvar](../pnvar.md).

NLP++ data types include integer, float, string, parse tree, and knowledge base types.

## See Also

[Tokens](Tokens.md)

[Variables](About_NLP++_Variables.md)

[Data Types](Variable_types.md)

[Special Variables](Special_Variables.md)

[Functions and Actions](Functions_and_Actions.md)

[Operators and Expressions](Operators_and_Expressions.md)

[Statements and Blocks](Statements_and_blocks.md)
