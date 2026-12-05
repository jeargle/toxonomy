# Target provenance

Two separate questions, two tables. Where a target exists on the tree of life is a
property of the target, so it is recorded once per vocabulary term. Which organisms a
particular toxin actually affects through that target is a property of the toxin, so it
is recorded per entity and per target. The second is never inherited from the first:
ricin's site is present in *Escherichia coli* ribosomes, and ricin still does not touch
them.

## Layer 1 — `target_range`

One row per (`molecular_target` term, clade), with `presence` of `present` or `absent`
and a reference. Clades are usually high rank. A deepest shared ancestor of the
`present` clades is computed on the website as the common prefix of their NCBI lineage
paths; it is a lower bound over what the catalog records, not a dated origin.

`absent` rows carry a documented loss or exception inside an otherwise covered clade,
and are what `scripts/check.py` tests susceptibility rows against.

## Layer 2 — `susceptibility`

One row per (entity, target term, clade):

| status | means |
|---|---|
| `susceptible` | a demonstrated or well-supported effect |
| `insensitive` | the target is present, and this entity does not act on it |
| `no_target` | the clade lacks the target altogether |

`evidence` says what kind of observation stands behind the row, because these claims
come from very different places and a sequence inference should not read like a
killing assay:

| evidence | means |
|---|---|
| `purified_target` | assay on the isolated or heterologously expressed target |
| `cell_or_organism` | assay on cells or whole organisms |
| `observational` | reported range of activity, not a controlled assay |
| `sequence_inference` | inferred from residues known to change sensitivity |

Absence of a row means nothing has been recorded, never that the entity has no effect
there. Coverage is deliberately partial: a half-filled table of cited rows is worth
more than a complete one of guesses. `check.py` also notes any target that has
susceptibility rows but no range rows, which is currently only the norepinephrine
transporter.

## Why clades live in their own table

`clade` holds the taxa these two layers use, separate from `taxon`, which holds producer
organisms. Producer distribution scoring counts the taxa the catalog samples
(`scripts/reconcile.py`), so adding `Metazoa` or `cellular organisms` to `taxon` would
corrupt every coverage figure. `clade` stores the NCBI lineage path with each clade, so
nesting questions ("is this producer inside its target's range?") are a string-prefix
test, with no tree needed. NCBI scientific names are homonymous across kingdoms —
*Gnathostomata* is both the jawed vertebrates (taxid 7776) and an echinoderm superorder
(35060) — which is why rows are keyed on taxid and the lineage is stored next to it.

## What the layers are for

1. **A toxin's reach is not its target's range.** The gap between them is where the
   biology is: an outer membrane nisin cannot cross, a ribosomal protein that shields
   the sarcin/ricin loop, a substituted residue in a sodium channel.
2. **A check on self-protection.** `self_protection = none required` claims the producer
   lacks the target. `check_self_protection` in `scripts/check.py` tests that against the
   range rows by prefix-matching the producer's NCBI lineage, and reports a note rather
   than failing: a target present in a clade can still be absent from, or unreachable in,
   one species of it. Seven claims currently sit inside their target's recorded range.
3. **Leads for `counter_adaptation`.** An `insensitive` row with no mechanism recorded is
   a lead, surfaced by the `v_insensitivity_leads` view and counted by `check.py`.
   Matching is by name, so a counter-adaptation row reading `birds` does not yet match a
   susceptibility row reading `Aves`.
4. **Convergence, asked target-side.** `v_susceptibility_gap` lists clades where one
   entity gets through and another does not.
