# Reversible Meaning Representation (RMR)

**RMR** is an open format for what a text means, made so that the text can be written
again from it: in the same language, or in another one.

[← Back to Help home](home.md)

```
text  --analyzer-->  RMR  --generator-->  text
```

An analyzer that writes RMR gives every program after it the same thing to read,
whatever language the text was in. That is useful for translation, and also for
search, question answering or filling a database.

> **RMR 0.2 is a draft.** Names may still change. It is a file format, not an engine
> feature: ordinary NLP++ passes write and read it, and no particular engine version
> is needed. This page is an introduction; the full definition is the
> [RMR specification](https://github.com/VisualText/rmr/blob/main/spec.md), which also lists
> [what changed since 0.1](https://github.com/VisualText/rmr/blob/main/spec.md#changes-since-01).

## Two layers

| Layer | Holds | Example |
|---|---|---|
| **Meaning** | who does what to whom, when, whether it is denied | *like*, present, the one who likes is *I* |
| **Expression** | how it was said | the subject was left out, a phrase came first, the Spanish word was *gustar* |

Everything about expression is inside a node named `expression`. So the rule to
remember is:

> **Delete every `expression`, and what is left is the meaning.**

Inside `expression`, the node `source` holds what only makes sense in the language
that was read, such as its words. A generator for another language ignores it.

## An example

"I like music" as a `.kbb` file, which is the easiest form to read:

```
rmr: rmr="0.2"
  sentences
    sentence1: text="I like music.", language=en
      entities
        entity1: type=pronoun, person=1, number=singular
          concept: label=I
        entity2: type=noun, number=singular
          concept: label=music, sense="music.n.01", ili=i73566, class=communication
      events
        event1: tense=present
          concept: label=like, sense="like.v.02", ili=i30622, class=emotion
          arguments
            argument1: role=experiencer, slot=subject, ref=entity1
            argument2: role=stimulus, slot=object, ref=entity2
```

The same as JSON, for other programs:

```json
{
  "rmr": "0.2",
  "sentences": [
    {
      "text": "I like music.",
      "language": "en",
      "entities": [
        { "id": "entity1", "type": "pronoun", "person": 1, "number": "singular",
          "concept": { "label": "I" } },
        { "id": "entity2", "type": "noun", "number": "singular",
          "concept": { "label": "music", "sense": "music.n.01", "ili": "i73566",
                       "class": "communication" } }
      ],
      "events": [
        { "id": "event1", "tense": "present",
          "concept": { "label": "like", "sense": "like.v.02", "ili": "i30622",
                       "class": "emotion" },
          "arguments": [
            { "role": "experiencer", "slot": "subject", "ref": "entity1" },
            { "role": "stimulus", "slot": "object", "ref": "entity2" }
          ] }
      ]
    }
  ]
}
```

Spanish *Me gusta la música* is built the other way round: the music is the subject.
In RMR it has the same event, with the same two arguments. What is Spanish about it
goes in `expression`:

```
        event1: tense=present
          concept: label=like, sense="like.v.02", ili=i30622, class=emotion
          arguments
            argument1: role=experiencer, slot=subject, ref=entity1
            argument2: role=stimulus, slot=object, ref=entity2
          expression
            source: word=gustar
```

## The parts

| Part | What it is |
|---|---|
| `entities` | what is talked about: things, people, times, groups |
| `events` | what happens or holds: usually one for each verb |
| `concept` | the word meaning of a node, see below |
| `arguments` | who and what takes part in an event |
| `relations` | what a preposition or conjunction ties on: *in the house*, *because it rained* |
| `modifiers` | adjectives and adverbs |
| `ref` | points to an entity or event of the same sentence by its id |

**A concept** has up to four attributes:

| Attribute | Value |
|---|---|
| `ili` | its number in the [Interlingual Index](https://github.com/globalwordnet/cili), the same for every language |
| `sense` | its name in WordNet 3.0: `music.n.01` |
| `label` | an English word for it |
| `class` | its broad kind: `person`, `artifact`, `emotion` |

**An argument** says the part something plays in two ways:

| Attribute | Value |
|---|---|
| `role` | the meaning: `actor`, `undergoer`, `experiencer`, `stimulus`, `recipient`, `place`, `instrument` ... |
| `slot` | where it stands beside the English verb: `subject`, `object`, `indirect`, `pivot` (the subject of *be*), `attribute` |

In "John broke the window" and "The window broke" the window has different slots and
the same role, `undergoer`.

**Common attributes**

| On | Meaning | In `expression` |
|---|---|---|
| an entity | `number`, `person`, `definite`, `quantity`, `quantifier`, `possessor` | `unsaid`, `article_dropped` |
| an event | `tense`, `aspect`, `mood`, `modal`, `negated`, `polite`, `state`, `complement` | `voice`, `form`, `subject` |
| a relation | `role`, `label`, `governor` | `fronted`, `comma` |

## Rules for writing RMR

1. **Do not guess.** Leave out what the analyzer cannot decide. A missing `role` means
   "not known".
2. **Number the ids in order**, `entity1`, `entity2`, with no gap, starting again in
   each sentence.
3. **`text` is for people.** A generator must not read it.
4. **Keep the layers apart.** How something was said goes in `expression`.

## One way to write it

Two analyzers that understood the same thing should write the same thing. Where there
are several ways, RMR 0.2 chooses one. The ones you will meet first:

| For | Write | Not |
|---|---|---|
| "my knee" | `possessor` = the id of an entity `I` | `determiner=my` |
| a question | `mood=interrogative` on the event | `question` on the sentence, unless it has no event |
| "could find" | `modal=can`, with `tense=past` or `tense=conditional` | `modal=could` |
| "would go" | `tense=conditional` | `modal=would` |
| "says that he knows" | `complement` = the id of "know" | a relation `that` |
| "the decision to leave" | `complement` on the entity "decision" | `complement_governor` |
| "those books" | `determiner=that`, `number=plural` | `determiner=those` |
| *o Tom*, "the United States" | the article in `source.determiner` | `definite=1` |
| the subjunctive | `source.subjunctive=1` | `mood=subjunctive` |
| a label of several words | `point of view` | `point_of_view` |

- `modal` is one of `can`, `may`, `must`, `should`.
- `person` is only for the personal pronouns. `number` is on every noun, `singular` too.
- **Write only what the language says.** English "knew" does not say whether the knowing
  went on; Portuguese *sabia* does. The English document has no `aspect` there, and
  that does not contradict the Portuguese one.

The [specification](https://github.com/VisualText/rmr/blob/main/spec.md#one-way-to-write-it)
has the full rules.

## Writing it from an analyzer

Build the tree in the knowledge base with [makeconcept](../makeconcept.md),
[addstrval](../addstrval.md) and [addnumval](../addnumval.md), as in any analyzer. Then
save it with `SaveKB`, one of the functions of the library pass `KBFuncs`:

```
SaveKB("rmr.kbb",G("rmr"),2);
```

`JsonKB`, in the same pass, does not write the JSON shown above: it puts a list one
level deeper (`"entities": { "entity": [ ... ] }`). For `rmr.json` an analyzer needs a
small writer of its own.

## Reading it in an analyzer

Give the analyzer an `rmr.json` as its input text and parse it with
[jsonparse](../jsonparse.md). This prints who takes part in each event:

```
@DECL
# "entity2" is the child "entities2" of the sentence
Label(L("sent"),L("ref")) {
    L("name") = strsubst(L("ref"),"entity","entities");
    L("name") = strsubst(L("name"),"event","events");
    L("con") = findconcept(findconcept(L("sent"),L("name")),"concept");
    return strval(L("con"),"label");
}
@@DECL

@CODE
L("in") = findconcept(findroot(),"input");
if (L("in"))
    rmconcept(L("in"));
L("in") = makeconcept(findroot(),"input");
jsonparse(readfile(G("$input")),L("in"));

L("i") = 1;
L("sent") = findconcept(L("in"),"sentences1");
while (L("sent")) {
    L("j") = 1;
    L("event") = findconcept(L("sent"),"events1");
    while (L("event")) {
        "who.txt" << strval(findconcept(L("event"),"concept"),"label");
        L("k") = 1;
        L("arg") = findconcept(L("event"),"arguments1");
        while (L("arg")) {
            "who.txt" << " " << strval(L("arg"),"slot") << "="
                << Label(L("sent"),strval(L("arg"),"ref"));
            L("k")++;
            L("arg") = findconcept(L("event"),"arguments" + str(L("k")));
        }
        "who.txt" << "\n";
        L("j")++;
        L("event") = findconcept(L("sent"),"events" + str(L("j")));
    }
    L("i")++;
    L("sent") = findconcept(L("in"),"sentences" + str(L("i")));
}
@@CODE
```

For "I like music" it writes:

```
like subject=I object=music
```

> ⚠️ **`jsonparse` names the objects of a list by their place**, `entities1`,
> `entities2`, and does not keep their `id`. That is why the ids must be numbered with
> no gap: `entity2` is then always `entities2`.

## How it compares

RMR belongs to the same family as **AMR** (Abstract Meaning Representation) and
**UMR** (Uniform Meaning Representation), and takes the names of its roles from UMR.
Those leave out how a sentence was worded on purpose. RMR keeps it, in a layer of its
own, because a generator needs it. UMR in turn covers things RMR 0.2 does not, such as
links between sentences and the order of events in time.

## See also

[RMR specification](https://github.com/VisualText/rmr) &nbsp;|&nbsp;
[Parse Trees](parsetrees.md) &nbsp;|&nbsp; [Lazy Loading](lazyload.md) &nbsp;|&nbsp;
[jsonparse](../jsonparse.md) &nbsp;|&nbsp;
[Knowledge Base Functions](../Table_of_Knowledge_Base_Functions.md)
