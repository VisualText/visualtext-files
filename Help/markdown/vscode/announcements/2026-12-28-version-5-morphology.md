# 📢 Announcement — Version 5: NLP++ Knows How Words Work

![Version 5 of the NLP++ engine: the stem cant- branches into forms such as canto, cantei and cantaram](VersionFive.png)

**NLP++ now has a formal system for morphology, the way words change their form.** It takes a
word apart into its root and features, and it builds the right form of a word from its root.

---

## What you can do with it

- 🔎 **Get the root and features of a word.** *cantaram* is the verb *cantar*, past, third
  person plural. The tokenizer does this for every word your dictionary gives no part of speech.
- ✍️ **Make a form from a root.** [inflect](../../inflect.md) does the reverse:

  ```
  inflect("go", "tense=past")               went
  inflect("child", "number=plural")         children
  ```

- 🍃 **Keep every meaning of a word, then choose.** *leaves* is the plural of *leaf* and also a
  form of the verb *leave*. A word now carries complete [readings](../../readings.md), and your
  rules rule out the ones that don't fit.
- 📝 **Write your own in VS Code.** A [morphology file](../../Morphology_Files.md) is a `.kbb`
  that lists endings and words. If you find a mistake, you fix a line.

---

## Three languages, ready to use

Portuguese (905,570 words), Spanish (556,426) and English (173,716) come with the VisualText
files, at about 3 MB each. To use one:

1. Update the engine to **5.1.0 or later**. An older one doesn't know these files.
2. In the `languages` folder of the VisualText files, find `pt-morph.kbb`, `es-morph.kbb` or
   `en-morph.kbb`.
3. Copy it to your analyzer's `kb/user` folder, and run the analyzer.

The Portuguese and Spanish files have their own open-source licenses. Check
[which](../../Transducers.md#ready-made-files) before you distribute an analyzer with one of them.

**Your existing analyzers run as before.** Nothing changes until you add one of these files.

---

## Also new: an open format for meaning

[Reversible Meaning Representation](../rmr.md) (RMR) is a draft format for what a sentence means,
designed so that the sentence can be written again from it, in the same language or another.

---

Version 3 was about how you **build and ship** an analyzer. Version 4 let you **watch it run**.
Version 5 is about the **words** themselves.

**Start here:** [Transducers](../../Transducers.md), for using the ready-made files, or
[Morphology Files](../../Morphology_Files.md), for writing your own.

**Read the full story, with diagrams:**
[Inside Version 5 of the VisualText NLP++ Engine](https://visualtext.org/inside-version-5-of-the-visualtext-nlp-engine-now-it-knows-how-words-work/)

_See more on the [Help home](../home.md)._
