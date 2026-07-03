# Brandeis Semantic Ontology: Data Release

This repository distributes the **Brandeis Semantic Ontology (BSO)**, a Generative-Lexicon ontology of English, as a set of JSON files.
BSO is a type hierarchy whose nodes carry GL qualia annotations (FORMAL, AGENTIVE, TELIC, CONSTITUTIVE), paired with a lexicon that links word forms to those types.

This release contains:

- **4,567 types**: 3,386 in the entity hierarchy (`data/json/types/entities.json`) and 1,181 in the event hierarchy (`data/json/types/events.json`).
- **52,521 lexical entries** across 24 part-of-speech files under `data/json/entries/` (nouns, verbs, adjectives, adverbs, and their multi-word "collocational" variants, plus closed-class entries).

## Origin of the JSON files

- **The ontology was published in the 2006–2007 paper series.** It is introduced in the founding paper (Pustejovsky et al., LREC 2006) and first evaluated in Havasi et al. (2007); "BSO 2006" is the conventional name for this expert-authored snapshot. See [Citing BSO](#citing-bso).
- **These JSON files are a converted form of it.** The original BSO is a pair of Smalltalk-era source exports (ontology + lexicon); they were converted to JSON by Marc Verhagen (Brandeis LLC), "with some simplifications": a faithful but lightly normalized projection of the source, not a byte-for-byte dump.

### Lineage

BSO is influenced by **SIMPLE**, another GL-oriented ontology published a few years earlier; both are implementations of Pustejovsky's Generative Lexicon.

```
Generative Lexicon (GL) theory
├── SIMPLE: multilingual GL lexicons         (Lenci et al. 2000)
│   └── PAROLE-SIMPLE-CLIPS: Italian impl.    (Ruimy & Toral 2008)
└── Brandeis Semantic Ontology: this release  (Pustejovsky et al. 2006)
```

Like SIMPLE, BSO organizes its types under three top-level divisions (**entity**, **event**, **property**), with natural / artifactual / complex distinctions encoded as ancestor types.
It is independently authored, though: SIMPLE was never part of BSO.

## Citing BSO

If you use this data, please cite the founding paper:

- Pustejovsky, Havasi, Saurí, Hanks, Rumshisky (2006). *Towards a Generative Lexical Resource: The Brandeis Semantic Ontology.* LREC 2006. <https://aclanthology.org/L06-1281/>

Related:

- Havasi, Rumshisky, Pustejovsky (2007). *An Evaluation of the Brandeis Semantic Ontology.* GL 2007. <https://www.cs.uml.edu/~arum/publications/HavasiGL2007.pdf>
- Rumshisky, Hanks, Havasi, Pustejovsky (2006). *Constructing a Corpus-based Ontology Using Model Bias.* FLAIRS 2006. <https://aaai.org/papers/flairs-2006-064/>

And more:

- Lenci et al. (2000). *SIMPLE: A General Framework for the Development of Multilingual Lexicons.* LREC. <https://aclanthology.org/L02-1111.pdf>
- Ruimy, Toral (2008). *More Semantic Links in the SIMPLE-CLIPS Database.* LREC 2008. <https://aclanthology.org/L08-1556/>

## Status and scope

This is the 2006 published snapshot.
A later, still-internal editorial revision of BSO exists (roughly 18 years of incremental curation past this snapshot); it is not part of this release and has known unfinished areas in its upper hierarchy.
This snapshot was chosen for first release because it is the one the published papers describe.

A few event types under `Event` are grammatical or implementation residue from the Smalltalk source rather than semantic event types: `Aux` (the auxiliaries *be* / *do* / *have*), `DisplayThis` (a discourse/display artifact), `Interesting Adverb Type`, and `Interjection`. They are retained in the data as-is for faithfulness to the source, but are non-semantic and can be ignored for most purposes.

Derived formats (flattened CSV tables, RDF/linked-data serializations) and a browsable presentation are planned but not yet included; this release is the canonical JSON only.

## License

Apache License 2.0. See [LICENSE](LICENSE).

