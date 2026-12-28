[← Help Contents](index.md) | [📘 NLP++ Textbook](NLP++_Textbook.md)

# Table of Special Functions

NLP++ has a set of special functions.  These have been listed here in table form for easy reference.  For examples of these functions, refer to the individual function pages included in the Special Functions section.

The return types include:  **STR** (string), **INT** (integer), and **BOOL** (Boolean). Boolean type is currently implemented by integer **1** (or non-zero) for **true** and **0** for **false**.  **NONE** indicates nothing is returned.

| **FUNCTION NAME** | **RETURNS** | **DESCRIPTION** |
| --- | --- | --- |
| [**callanalyzer(pnode, concept, analyzer_str)**](callanalyzer.md) | **BOOL(1,0)** | Run another analyzer's passes on the subtree under pnode, sharing this parse tree and knowledge base. The analyzer is loaded once and stays in memory. **(New in 4.1.0)** |
| [**callconcept()**](callconcept.md) | **CONCEPT** | In an analyzer run by callanalyzer, the concept it was given for its results. **(New in 4.1.0)** |
| [**debug()**](debug.md) | **BOOL(1,0)** | No op. Convenient breakpoint for debugging from C++ compiler. |
| [**dropreadings(node,condition)**](dropreadings.md) | **INT** | Rule out the readings that do fit; returns how many are left. **(New in 4.3.0)** |
| [**exitpass()**](exitpass.md) | **NONE** | Exit from the current pass file immediately, without performing rule matching (if any). |
| [**fail()**](fail.md) | **NONE** | In CHECK Region, abort the rule that has just matched. Noop elsewhere. See succeed(). |
| [**findana**](findana.md) | **BOOL(1,0)** | See if named project is already resident in memory. **(New in 1.6)** |
| [**findreading(node,condition)**](findreading.md) | **CON** | The first reading that fits the condition, or 0. **(New in 4.3.0)** |
| [**hitconf(hits_num, total_num, fudge_num)**](hitconf.md) | **INT (0 to 100)** | Calculate the keyword density. Fudge factor is typically 3 to 20. |
| [**interactive()**](interactive.md) | **BOOL(1,0)** | True if analyzer is being run in an interactive environment, e.g., inside VisualText. |
| [**inflect(root,condition,transducer)**](inflect.md) | **STR** | The form of a word that fits best, such as the past of *go*, or 0. **(New in 5.1.0)** |
| [**inflections(root,condition,transducer)**](inflections.md) | **ARRAY** | All the forms of a word that fit. **(New in 5.1.0)** |
| [**isarray(value)**](isarray.md) | **BOOL(1,0)** | True if the value is an array (more than one element). **(New in 4.2.34)** |
| [**iscon(value)**](iscon.md) | **BOOL(1,0)** | True if the value is a knowledge base concept. **(New in 4.2.34)** |
| [**isfloat(value)**](isfloat.md) | **BOOL(1,0)** | True if the value is a floating-point number. **(New in 4.2.34)** |
| [**isnum(value)**](isnum.md) | **BOOL(1,0)** | True if the value is an integer. An unset variable reads as 0, so it is one. **(New in 4.2.34)** |
| [**ispn(value)**](ispn.md) | **BOOL(1,0)** | True if the value is a parse tree node. **(New in 4.2.34)** |
| [**isstr(value)**](isstr.md) | **BOOL(1,0)** | True if the value is a string, including "" and digit strings. **(New in 4.2.34)** |
| [**keepreadings(node,condition)**](keepreadings.md) | **INT** | Rule out the readings that don't fit; returns how many are left. **(New in 4.3.0)** |
| [**mkdir(dir_str)**](mkdir.md) | **BOOL(1,0)** | Create a directory. Operating system-dependent. |
| [**morph(word,transducer)**](morph.md) | **ARRAY** | The readings that the analyzer's [transducers](Transducers.md) give a word. **(New in 5.0.0)** |
| [**permuten(tot_num)**](permuten.md) | **INT ARR** | Permute integers 0 to (tot_num - 1) such that array element k will never be equal to k. |
| [**readings(node)**](readings.md) | **ARRAY** | The readings (complete analyses) of a word. **(New in 4.3.0)** |
| [**succeed()**](succeed.md) | **NONE** | In CHECK Region and CODE Region, succeed without executing further code. See fail(). |
| [**system(str)**](system.md) | **BOOL(1,0)** | Execute str as operating system command. |
| [**today()**](today.md) | **STR** | Format the current date and time as a string. |
|   |   |   |

## See Also

[Knowledge Base Functions](Table_of_Knowledge_Base_Functions.md)

[Formatting and I/O Functions](Table_of_Formatting_and_I_O_Functions.md)

[Parse Tree Functions](Table_of_Parse_Tree_Functions.md)

[String Functions](Table_of_String_Functions.md)

[Spelling Functions](Table_of_Spelling_Functions.md)
