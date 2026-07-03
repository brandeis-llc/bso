"""Build the curated data sample for the BSO overview site.

Reads the canonical BSO JSON (``data/json/``) and writes
``docs/_data/samples.json`` for the Jekyll site to render. The output has
three sections:

- ``hierarchy``: the top of the type tree, as a flat pre-ordered list of
  ``{name, parent, branch, depth, n_children}`` rows down to ``MAX_DEPTH``.
  The flat-with-depth shape lets the template render an indented list
  without recursion.
- ``examples``: one entity card per lemma in ``EXAMPLES``, each with the
  resolved type, its ancestor path, and the qualia along that path (tagged
  local vs inherited).
- ``event_examples``: one event card per verb in ``EVENT_EXAMPLES``, each
  with the resolved event type, its ancestor path, and the argument roles
  along that path.

All content is read from the source data; nothing is hand-entered, so the
page stays in sync with the JSON.
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JSON_DIR = ROOT / 'data' / 'json'
OUT_DIR = ROOT / 'docs' / '_data'

MAX_DEPTH = 2  # roots are depth 0, so this yields three levels

# One entity example per FORMAL category, chosen so each lemma's primary
# sense is unambiguous and its qualia are illustrative:
#   potato - natural kind (no creation origin)
#   bread  - artifactual food (indirectAgentive = Bake Activity)
#   spoon  - instrument (functional telic)
EXAMPLES = ['potato', 'bread', 'spoon']

# One event example (a verb). Event types carry argument roles
# (externalArgument, theme, instrument, ...) rather than qualia, so the event
# card shows a different feature structure from the entity cards.
EVENT_EXAMPLES = ['bake']

# Non-semantic event types carried over from the Smalltalk source: grammatical
# or implementation catch-alls parked directly under Event (auxiliaries,
# interjections, a display/discourse artifact, a placeholder node). They are
# kept in the tree but flagged via the ``residue`` field so the page can mark
# them with a footnote; they remain in the source JSON.
RESIDUE_TYPES = {'Aux', 'DisplayThis', 'Interesting Adverb Type', 'Interjection'}

# Qualia keys surfaced on the entity cards.
CORE_QUALIA = {
    'directAgentive', 'indirectAgentive', 'agentive',
    'directTelic', 'indirectTelic', 'instrumentTelic',
    'hasElement', 'isElementOf', 'constitutive', 'constitutiveRelation',
}

# Map each qualia key to its GL quale for display. This covers three of the
# four qualia; FORMAL is not a key here (it is the type's position in the
# hierarchy). hasElement / isElementOf are grouped under CONSTITUTIVE as
# part-whole relations, per GL's definition of the constitutive quale; the
# data uses them that way (e.g. Beer hasElement Alcohol alongside
# constitutive Alcohol).
QUALIA_FAMILY = {
    'directAgentive': 'AGENTIVE', 'indirectAgentive': 'AGENTIVE',
    'agentive': 'AGENTIVE',
    'directTelic': 'TELIC', 'indirectTelic': 'TELIC',
    'instrumentTelic': 'TELIC',
    'hasElement': 'CONSTITUTIVE', 'isElementOf': 'CONSTITUTIVE',
    'constitutive': 'CONSTITUTIVE', 'constitutiveRelation': 'CONSTITUTIVE',
}


def load_types() -> tuple[dict, dict]:
    """Return (types, branch_of) merged across entities and events."""
    types: dict[str, dict] = {}
    branch_of: dict[str, str] = {}
    for branch, fname in (('entity', 'entities.json'),
                          ('event', 'events.json')):
        data = json.loads((JSON_DIR / 'types' / fname).read_text())
        for name, rec in data.items():
            types[name] = rec
            branch_of[name] = branch
    return types, branch_of


def build_child_index(types: dict) -> dict[str, list[str]]:
    children = defaultdict(list)
    for name, rec in types.items():
        for parent in rec.get('parents', []) or []:
            children[parent].append(name)
    for k in children:
        children[k].sort()
    return children


def find_roots(types: dict) -> list[str]:
    """Types whose parents are absent or point outside the type set."""
    roots = []
    for name, rec in types.items():
        parents = rec.get('parents', []) or []
        if not parents or all(p not in types for p in parents):
            roots.append(name)
    return sorted(roots)


def emit_hierarchy(types, children, branch_of) -> list[dict]:
    rows: list[dict] = []

    def walk(name: str, depth: int, parent: str) -> None:
        kids = children.get(name, [])
        rows.append({
            'name': name,
            'parent': parent,
            'branch': branch_of.get(name, ''),
            'depth': depth,
            'n_children': len(kids),
            'residue': name in RESIDUE_TYPES,
        })
        if depth < MAX_DEPTH:
            for kid in kids:
                walk(kid, depth + 1, name)

    for root in find_roots(types):
        walk(root, 0, '')
    return rows


def ancestors_path(name: str, types: dict) -> list[str]:
    """First-parent chain from name up to a root (one representative path)."""
    path = [name]
    seen = {name}
    cur = name
    while True:
        parents = types.get(cur, {}).get('parents', []) or []
        nxt = next((p for p in parents if p in types and p not in seen), None)
        if nxt is None:
            break
        path.append(nxt)
        seen.add(nxt)
        cur = nxt
    return path


def collect_qualia(chain: list[str], types: dict) -> list[dict]:
    """Qualia along the ancestor chain, tagged local (depth 0) vs inherited."""
    out: list[dict] = []
    for i, t in enumerate(chain):
        cq = types.get(t, {}).get('core_qualia', {}) or {}
        for role, value in cq.items():
            if role not in CORE_QUALIA:
                continue
            out.append({
                'family': QUALIA_FAMILY[role],
                'role': role,
                'value': value,
                'on_type': t,
                'inherited': i > 0,
            })
    return out


def load_noun_entries() -> dict[str, list[str]]:
    """stem -> [gltype, ...] from the entity-noun lexicon."""
    path = JSON_DIR / 'entries' / 'NounEntry-Entities.json'
    data = json.loads(path.read_text())
    stem_to_types: dict[str, list[str]] = defaultdict(list)
    for e in data.get('entries', []):
        stem = (e.get('stem') or '').lower()
        gltype = e.get('gltype')
        if stem and gltype and gltype not in stem_to_types[stem]:
            stem_to_types[stem].append(gltype)
    return stem_to_types


def emit_examples(types, stem_to_types) -> list[dict]:
    cards = []
    for lemma in EXAMPLES:
        gltypes = stem_to_types.get(lemma, [])
        if not gltypes:
            print(f'  WARN: lemma {lemma!r} not found in noun entries')
            continue
        gltype = gltypes[0]  # primary sense
        chain = ancestors_path(gltype, types)
        cards.append({
            'lemma': lemma,
            'gltype': gltype,
            'senses': gltypes,
            'path': chain,
            'qualia': collect_qualia(chain, types),
            'formal': types.get(gltype, {}).get('type_class', ''),
        })
    return cards


def load_verb_entries() -> dict[str, list[str]]:
    """stem -> [event gltype, ...] from the verb lexicon."""
    path = JSON_DIR / 'entries' / 'VerbEntry.json'
    data = json.loads(path.read_text())
    stem_to_types: dict[str, list[str]] = defaultdict(list)
    for e in data.get('entries', []):
        stem = (e.get('stem') or '').lower()
        gltype = e.get('gltype')
        if stem and gltype and gltype not in stem_to_types[stem]:
            stem_to_types[stem].append(gltype)
    return stem_to_types


def collect_roles(chain: list[str], types: dict) -> list[dict]:
    """Argument roles along the event ancestor chain.

    The chain runs leaf to root, so the first filler seen for a role is the
    most specific; later, more generic restatements of the same role are
    dropped. Bare ``TopType`` fillers (the uninformative top of the ontology)
    are skipped, leaving only contentful roles.
    """
    out: list[dict] = []
    seen: set[str] = set()
    for i, t in enumerate(chain):
        roles = types.get(t, {}).get('roles', {}) or {}
        for role, filler in roles.items():
            key = role.lstrip('#')
            if key in seen or filler == 'TopType':
                continue
            seen.add(key)
            out.append({
                'role': key,
                'filler': filler,
                'on_type': t,
                'inherited': i > 0,
            })
    return out


def emit_event_examples(types, verb_stem_to_types) -> list[dict]:
    cards = []
    for lemma in EVENT_EXAMPLES:
        gltypes = verb_stem_to_types.get(lemma, [])
        if not gltypes:
            print(f'  WARN: verb {lemma!r} not found in verb entries')
            continue
        gltype = gltypes[0]
        chain = ancestors_path(gltype, types)
        cards.append({
            'lemma': lemma,
            'gltype': gltype,
            'senses': gltypes,
            'path': chain,
            'roles': collect_roles(chain, types),
        })
    return cards


def main() -> int:
    types, branch_of = load_types()
    children = build_child_index(types)
    stem_to_types = load_noun_entries()

    hierarchy = emit_hierarchy(types, children, branch_of)
    examples = emit_examples(types, stem_to_types)
    event_examples = emit_event_examples(types, load_verb_entries())

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        'meta': {
            'total_types': len(types),
            'max_depth': MAX_DEPTH,
            'hierarchy_nodes': len(hierarchy),
        },
        'hierarchy': hierarchy,
        'examples': examples,
        'event_examples': event_examples,
    }
    out = OUT_DIR / 'samples.json'
    out.write_text(json.dumps(payload, indent=2) + '\n')
    print(f'Wrote {out}')
    print(f'  hierarchy nodes (<= depth {MAX_DEPTH}): {len(hierarchy)}')
    print(f'  entity example cards: {len(examples)}')
    for c in examples:
        print(f'    {c["lemma"]} -> {c["gltype"]} '
              f'({len(c["qualia"])} qualia, path len {len(c["path"])})')
    print(f'  event example cards: {len(event_examples)}')
    for c in event_examples:
        print(f'    {c["lemma"]} -> {c["gltype"]} '
              f'({len(c["roles"])} roles, path len {len(c["path"])})')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
