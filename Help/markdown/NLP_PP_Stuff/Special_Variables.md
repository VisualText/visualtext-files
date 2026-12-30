[← Help Contents](../index.md) | [📘 NLP++ Textbook](../NLP++_Textbook.md)

# Special Variables

To get useful information from the parse tree and other sources when analyzing a text, some special variable names have been provided. All start with a dollar sign (**$**). No such variable names are usable with suggested (**S**) variables, at present.

## Notes on Special Variables

1. Special variable names must be quoted, e.g., N("$text", 2), except in [dot notation](About_NLP++_Variables.md#dot-notation), e.g., N2.$text.

1. You should not assign to or create your own "dollar" variables. NLP++ reserves all variable names that start with a dollar sign.

## Types of Special Variables

These special variables have been organized into the following four groups:

- File Variables

- Letter Case Variables

- Test Variables

- Text Variables

A consolidated table of NLP++ special variables is provided below. Each item in the table is also detailed in individual topics in the Special Variables section.

## Table of Special Variables

| **VARIABLE NAME** | **VARIABLE TYPES** | **DESCRIPTION** |
| --- | --- | --- |
| [**$treetext**](../$treetext.md) | **N, X** | Fetch the 'cleaned up' (removing leading and trailing, convert separators to single space) text gleaned from a node's subtree. Uses the parse tree as input, not text buffer. Analogous to $text. Difference between $treetext and $text is $text returns text from the input text buffer while $treetext returns text from the parse tree. So, if you have removed some nodes from a tree with an excise(), $treetext returns the text minus the excised elements, while $text returns everything in the input text buffer, including the text under excised nodes. |
| [**$text**](../$text.md) | **N, X** | Fetch the text covered by the node. Cleanup whitespace (removing leading and trailing, convert separators to single space). Uses the original text buffer, rather than the subtree under the node, in order to gather text. See also $treetext and $treeraw. |
| [**$treeraw**](../$treeraw.md) | **N, X** | Fetch the text covered by the node from the parse tree. Text is not 'cleaned up'. Analogous to $treetext. See also $treetext and $raw. |
| [**$raw**](../$raw.md) | **N, X** | Fetch the 'cleaned up' text covered by the node from the text buffer. See also $treetext, $treeraw and $text. |
| [**$xmltext**](../$xmltext.md) | **N, X** | Same as $raw***,*** but converts characters that are special to HTML and XML. E.g., "<" is converted to "&lt;". |
| [**$length**](../$length.md) | **N, X** | Get the length of node's text. |
| [**$ostart**](../$ostart.md) | **N, X** | Start offset of the referenced node in the input text. |
| [**$oend**](../$oend.md) | **N, X** | End offset of the referenced node in the input text. |
| [**$start**](../$start.md) | **N, X** | Check if referenced node has left sibling in parse tree. Evaluates to 1** **if the referenced node has no left sibling, else 0. |
| [**$end**](../$end.md) | **N, X** | Check if referenced node has right sibling in parse tree. Evaluates to 1** **if referenced node has no right sibling, else 0. |
| [**$apppath**](../$apppath.md) | **G** | Get base directory path for current application. E.g., "D:\dev\apps\Resume". |
| [**$anaspath**](../$anaspath.md) | **G** | Get parent directory for the analyzers. **NEW 2.1.0** |
| [**$kbpath**](../$kbpath.md) | **G** | Get base directory path for the kb / user directory. E.g., "D:\dev\apps\Resume\kb\user". **NEW 1.27.0** |
| [**$input**](../$input.md) | **G** | Get full input file. E.g., "D:\apps\Resume\input\Dev1\rez.txt" |
| [**$inputparent**](../$inputparent.md) | **G** | $inputparent returns "Dev1" assuming input file is "D\apps\Resume\input\Dev1\text.txt". **NEW 1.26.0** |
| [**$inputpath**](../$inputpath.md) | **G** | Get input file path. E.g., "D:\apps\Resume\input\Dev1" |
| [**$inputname**](../$inputname.md) | **G** | Get input file name. E.g., "rez.txt" |
| [**$inputhead**](../$inputhead.md) | **G** | Get input file head. E.g., "rez" |
| [**$inputtail**](../$inputtail.md) | **G** | Get input file tail. E.g., "txt" |
| **$passnum** | G | Get current pass number. **NEW 2.0.2.4** |
| **$rulenum** | G | Get current rule number within current pass. **NEW 2.0.2.4** |
| [**$dev**](../$dev.md) | G | Check if the engine was run with **-DEV**. Returns 1 under -DEV, else 0. Use it to gate an analyzer's own diagnostic passes on what the caller asked for. **NEW 3.8.4** |
| [**$os**](../$os.md) | G | Operating system the engine runs on: `windows`, `linux` or `macos`. **NEW 4.2.15** |
| [**$silent**](../$silent.md) | G | Check if the engine was run with **-SILENT**. Returns 1 under -SILENT, else 0. Note -SILENT also suppresses the analyzer's own output files. **NEW 3.8.4** |
| [**$datum**](../$datum.md) | G | The string passed with **-DATUM** (or `datum=` from Python or Node.js), such as the output format the caller wants; 0 if none. |
| [**$isdirrun**](../$isdirrun.md) | G | Check if the engine is processing a directory of files instead of an individual file. Returns 1 if it is analyzing a directory, else 0. **NEW 1.26.0** |
| [**$isfirstfile**](../$isfirstfile.md) | G | Check if is first file processed in a directory. Returns 1 if it is the first file, else 0. **NEW 1.24.0** |
| [**$islastfile**](../$islastfile.md) | G | Check if is last file processed in a directory. Returns 1 if it is the last file, else 0. **NEW 1.24.0** |
| [**$isfirstzone**](../$isfirstzone.md) | G | In zone mode, 1 while the first zone runs, else 0. **NEW 4.2.47** |
| [**$islastzone**](../$islastzone.md) | G | In zone mode, 1 while the last zone runs, else 0. **NEW 4.2.47** |
| [**$allcaps**](../$allcaps.md) [**$uppercase**](../$uppercase.md) | **N** | Check if token underlying node is all uppercase. Returns 1 if token is all uppercase. If multiple words (even if all are all-caps), returns 0. WARN: Not identical to the **uppercase**() PRE Action. |
| [**$lowercase**](../$lowercase.md) | **N** | Check if token underlying node is all lowercase. Returns 1 if token is all lowercase If multiple words (even if all are all-caps), returns 0. WARN: Not identical to the **lowercase**() PRE Action. |
| [**$cap**](../$cap.md) | **N** | Check if token underlying node is a capitalized word. Returns 1 if token is a capitalized word. WARN: Not identical to the **cap**() PRE Action. |
| [**$mixcap**](../$mixcap.md) | **N** | Check if token underlying node is a mixed-capitalized word. Returns 1 if token is a mixed-capitalized word. Examples: "MIchigan", "abcD". |
| [**$exists**](../$exists.md) | **N** | Check if node exists in parse tree. Returns 1 if node exists, else 0. |
| [**$unknown**](../$unknown.md) | **N** | Check if token underlying node is an unknown word. Returns 1 if token underlying node is unknown. WARN: Not identical to the **unknown**() PRE Action. Requires a **lookup**() CODE Action prior to any use of this special variable. |

| **Notes**: The $uppercase, $lowercase, $cap, and $unknown differ from the analogous PRE Actions in that they all traverse down to the "leafiest" node they can find, in order to perform their check. The corresponding PRE Actions only chain down if the [s] flag is present in the associated phrase element(s). Also, the $ variables are not stopped by a [base] attribute in a node. |
| --- |

## See Also

[Variables](About_NLP++_Variables.md)
