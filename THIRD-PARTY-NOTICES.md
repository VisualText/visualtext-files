# Third-party notices

The [MIT License](LICENSE) covers this repository **except** the files below.
They are derived from third-party linguistic data and stay under the licence
of their source. If you redistribute them, or a work built from them, follow
that licence, not the MIT License.

| Files | Derived from | Licence |
|---|---|---|
| `languages/Portuguese/pt-full.dict`<br>`languages/Portuguese/pt-full.kbb`<br>`languages/Portuguese/pt-lemmas-full.kbb`<br>`languages/Portuguese/pt-morph.kbb` | The Portuguese dictionary of [FreeLing](https://github.com/TALP-UPC/FreeLing) (`data/pt/dictionary`), extracted from [LABEL-LEX](http://label.ist.utl.pt/pt/labellex_pt.php) (Laboratório de Engenharia da Linguagem, Universidade Técnica de Lisboa) and adapted to FreeLing by Pablo Gamallo and Marcos Garcia (Universidade de Santiago de Compostela) | GNU General Public License v3: [LICENSES/GPL-3.0.txt](LICENSES/GPL-3.0.txt) |
| `languages/Spanish/es-full.dict`<br>`languages/Spanish/es-full.kbb`<br>`languages/Spanish/es-lemmas-full.kbb`<br>`languages/Spanish/es-morph.kbb` | The Spanish dictionary of [FreeLing](https://github.com/TALP-UPC/FreeLing) (`data/es/dictionary`), extracted from the Spanish Resource Grammar, Institut Universitari de Lingüística Aplicada, Universitat Pompeu Fabra | Lesser General Public License for Linguistic Resources: [LICENSES/LGPL-LR.txt](LICENSES/LGPL-LR.txt) |

The sources and their licences are as FreeLing's
[COPYING](https://github.com/TALP-UPC/FreeLing/blob/master/COPYING) file states
them (section 2b, items 12 and 17).

## Changes made to the source data

These files are not copies. They reshape FreeLing's `form lemma tag` lines:

- one line per form and part of speech (`.dict`);
- one concept per form, with one reading per analysis (`.kbb`): `pos=`,
  `raiz=` (the lemma), `gen=`, `num=`, `pes=` and `tem=` codes;
- a form → lemma table (`*-lemmas-full.kbb`, by `python/kbb_lemmas.py`).

[`python/gen_es_full.py`](python/gen_es_full.py) builds the Spanish files from
FreeLing's data and says how to fetch it. The Portuguese files were built the
same way in June 2026; that script is not in this repository yet.

`pt-morph.kbb` and `es-morph.kbb` hold the readings of `pt-full.kbb` (with
`pt-verbs-extra.kbb`) and `es-full.kbb` as roots and classes of endings, with
English attribute names. [`python/gen_morph.py`](python/gen_morph.py) makes them.
It also makes adverbs in `-mente` from the Portuguese adjectives.
The `guess-...` classes of `pt-morph.kbb` are rules from that script and are MIT.

`pt-full.kbb` and `pt-full.dict` also carry verb readings that are not from
FreeLing: for the forms that both `pt-full` and the verbs of
`languages/Portuguese/pt-verbs-extra.txt` have (*acesso*, *revista*),
[`python/gen_pt_verbs.py`](python/gen_pt_verbs.py) adds the missing `pos=v`
readings to the `pt-full` entry instead of writing the form to
`pt-verbs-extra`, since the engine keeps only one file's entry for a word.
