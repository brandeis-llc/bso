---
layout: default
title: Brandeis Semantic Ontology
---

The **Brandeis Semantic Ontology (BSO)** is a Generative-Lexicon ontology of English:
a type hierarchy whose nodes carry GL feature structure (qualia like FORMAL,
AGENTIVE, TELIC, CONSTITUTIVE for entities; argument roles for events), paired
with a lexicon that maps word forms to those types.
This page shows a small sample to convey the shape of the resource; the full data is in the
[GitHub repository](https://github.com/brandeis-llc/bso), released under the Apache License 2.0.
It covers {{ site.data.samples.meta.total_types }} types in total.

BSO organizes its types under two top-level divisions, **Entity** and
**Event**, which hold almost all the content. The two carry different feature
structure, so the worked examples below are split into one subsection each.

## Worked examples

### Entities

An entity type's feature structure is built from the four **GL qualia roles**:
FORMAL (what kind of thing it is), CONSTITUTIVE (its parts), TELIC (its
purpose), and AGENTIVE (its origin). The type sits in the is-a hierarchy and
inherits qualia from its ancestors. One example per FORMAL category (natural /
artifactual / instrument):

<div class="cards">
{% for c in site.data.samples.examples %}
  <div class="card">
    <div class="card-head">
      <span class="lemma">{{ c.lemma }}</span>
      <span class="arrow">&rarr;</span>
      <span class="gltype">{{ c.gltype }}</span>
    </div>
    {% if c.senses.size > 1 %}
    <div class="senses">senses: {{ c.senses | join: ", " }}</div>
    {% endif %}
    <div class="path">{{ c.path | join: "  &lt;  " }}</div>
    <table class="qualia">
      <tbody>
      {% for q in c.qualia %}
        <tr>
          <td class="fam fam-{{ q.family }}">{{ q.family }}</td>
          <td class="role">{{ q.role }}</td>
          <td class="val">{{ q.value }}{% if q.inherited %} <span class="inh">from {{ q.on_type }}</span>{% endif %}</td>
        </tr>
      {% endfor %}
      </tbody>
    </table>
  </div>
{% endfor %}
</div>

### Events

Events are organized differently. In the data, event types carry **no qualia**;
they specify **argument roles** instead (agent via `externalArgument`, plus
theme, instrument, goal, source), each constrained by a semantic type. This is
closer to frame semantics and semantic-role labeling than to qualia structure,
and BSO's event hierarchy was shaped largely by Corpus Pattern Analysis of verb
usage (Pustejovsky et al. 2006). The verb *bake* can resolve to *Bake Activity*,
the same event that supplies *bread*'s creation origin above:

<div class="cards">
{% for c in site.data.samples.event_examples %}
  <div class="card">
    <div class="card-head">
      <span class="lemma">{{ c.lemma }}</span>
      <span class="arrow">&rarr;</span>
      <span class="gltype">{{ c.gltype }}</span>
    </div>
    {% if c.senses.size > 1 %}
    <div class="senses">senses: {{ c.senses | join: ", " }}</div>
    {% endif %}
    <div class="path">{{ c.path | join: "  &lt;  " }}</div>
    <table class="qualia">
      <tbody>
      {% for r in c.roles %}
        <tr>
          <td class="fam fam-ROLE">ROLE</td>
          <td class="role">{{ r.role }}</td>
          <td class="val">{{ r.filler }}{% if r.inherited %} <span class="inh">from {{ r.on_type }}</span>{% endif %}</td>
        </tr>
      {% endfor %}
      </tbody>
    </table>
  </div>
{% endfor %}
</div>

## The top of the type hierarchy

The natural / artifactual / instrument distinctions that the entity examples
turn on are encoded as ancestor types in this tree.

**How to read this.** Indentation is the is-a hierarchy: each indented type is a
*subtype* of the one above it at the next level out (e.g. *Group* is a subtype
of *Entity*; *Animal Group* is a subtype of *Group*). Only the top three levels
are shown: {{ site.data.samples.meta.hierarchy_nodes }} of
{{ site.data.samples.meta.total_types }} types. A trailing **+N subtypes** marks a
type that has N further child types below it, not shown at this depth.

<ul class="tree">
{% for n in site.data.samples.hierarchy %}
  <li class="depth-{{ n.depth }}" style="--depth: {{ n.depth }};">
    <span class="type">{{ n.name }}</span>{% if n.residue %}<sup class="residue-mark">*</sup>{% endif %}
    {% if n.depth == site.data.samples.meta.max_depth and n.n_children > 0 %}<span class="more">+{{ n.n_children }} subtypes</span>{% endif %}
  </li>
{% endfor %}
</ul>

<p class="footnote"><span class="residue-mark">*</span> Grammatical or
implementation residue carried over from the Smalltalk source (auxiliaries,
interjections, a discourse/display artifact, a placeholder node), parked
directly under <em>Event</em> rather than genuine semantic event types.
Retained in the data for faithfulness to the source; safe to ignore.</p>

