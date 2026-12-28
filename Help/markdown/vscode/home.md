<img src="NLPppLogo.png" alt="NLP++" width="120" />

# NLP++ for VS Code — Help

Welcome to the **NLP++ Language Extension** for Visual Studio Code. This page is the
hub for the extension's help. Pick a topic below, or open any of these any time from
the **Help** view in the NLP++ sidebar or the 📖 book button on the view toolbars.

---

# 📘 Now Available — The NLP++ Textbook

[![The NLP++ Textbook](TextbookLaunch.png)](https://book.visualtext.org)

**The first textbook on the NLP++ programming language is here — available world-wide.**
Written for programmers, it takes you from these help pages to real fluency: how the
language works, and how to build analyzers that parse text and extract information
**deterministically**.

NLP++ needs **no training data** — you write the rules and the analyzer behaves predictably
every time. That makes it a strong, auditable alternative to an LLM in **agentic flows**:
the logic is human-written code you can read, [test](testing.md), and ship.

### 🛒 Get your copy

- **Amazon** — [amazon.visualtext.org](https://amazon.visualtext.org)
- **BPB Online** — [book.visualtext.org](https://book.visualtext.org)

---

## Getting started

- **[Quick Start](quickstart.md)** — install the engine, create or open an analyzer, and run it over text.
- **Claude Prompts** — let Claude help you build a prototype analyzer. The Help view lists several ready-to-paste prompts, one per task; choose the one you need and it opens with your machine's engine and analyzer paths already filled in. Start with [**Prime Claude for NLP++**](prompts/00-prime-claude.md), the first entry, then see [**General pointers: Claude + NLP++**](prompts/01-general-pointers.md) for an overview of the library.
- **[Parse Trees](parsetrees.md)** — read the `.tree` files your passes produce, and draw any tree as a linguistic diagram you can zoom, drill into, and click back into the text.
- **[Calling Analyzers from Python & Node.js](packages.md)** — drive an analyzer from your own code with the [`NLPPlus`](https://pypi.org/project/NLPPlus/) (PyPI) / [`nlpplus`](https://www.npmjs.com/package/nlpplus) (npm) packages: pass data in, get results back.
- **[Compiling Analyzers](compiling.md)** — turn an analyzer (and/or its knowledge base) into a fast compiled C++ library.
- **[Regression Testing](testing.md)** — set up golden-file regression tests so you catch changes in your analyzer's output.
- **[Lazy Loading](lazyload.md)** — keep startup fast and memory low by loading knowledge-base data only when it's needed.
- **[Large Files](largefiles.md)** — analyze large inputs one zone at a time (forms, sections, paragraphs) with zone mode, and keep large dictionaries and KBs fast with lazy loading.
- **[Command Line](commandline.md)** — every `nlp.exe` switch, the exit codes, and examples for running an analyzer from a terminal, a script or CI.
- **[Meaning Representation (RMR)](rmr.md)** — an open format for what a text means, from which the text can be written again, in the same language or another.

## What's new — Version Notes

Significant releases get a short "what's new" page. The newest one you haven't seen
opens automatically the first time you run that version.

- **[Version 5 — NLP++ Knows How Words Work](announcements/2026-12-28-version-5-morphology.md)**
- **[Version 4 — NLP++ Is Debuggable](versions/4.0.0.md)**
- **[Version 3 — NLP++ Is Now a First-Class Language in VS Code](versions/3.9.0.md)**
- **[3.2.0 — Help system, regression testing & Python passes](versions/3.2.0.md)**
- **[Version 3 — Compiled, Cloud-Built, and on npm](versions/3.0.0.md)**

## More help

- **[Master Help Index](../index.md)** — the full VisualText / NLP++ help table of contents.
- **[NLP++ Functions](../NLP_PP_Stuff/Functions.md)** and **[NLP++ Variables](../NLP_PP_Stuff/About_NLP++_Variables.md)**.