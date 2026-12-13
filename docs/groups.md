# Groups and biosynthetic genes

Two additions that answer one question: when is "one entity" a true statement about
a molecule that several organisms make?

## The entity is the unit of evidence

An entity should follow a single origin: one gene family or superfamily, or one
biosynthetic route. That is how the conotoxins were split (nine superfamilies, one
entity each), and it is why producers, folds, immunity and susceptibility rows hang off
the entity. A name people use for a molecule does not always follow an origin. The
cardenolides are the clear case: plants from several unrelated families make them, and
the enzyme that starts the pathway is not the same in all of them.

## Groups: a name without a claim

A group is a named list of entities, in two tables.

| table | one row per | columns |
|---|---|---|
| `entity_group` | group | `group_id`, `name`, `kind`, `scope`, `description`, `basis` |
| `entity_group_member` | (group, entity) | `group_id`, `entity_id`, `note` |

`kind` is `chemical_family` (cardenolides, cardiac glycosides), `producer_group`
(cone-snail venom peptides), `protein_family` (venom phospholipases A2, where the
members share a fold and a reaction but not a recruitment) or `convergence_group`
(the sarcin/ricin loop attackers, whose members share a target or a mechanism and no
fold at all). `scope` is free text, such as `Conus (NCBI taxid 6490)`.

A `convergence_group` is the mirror of a `protein_family` group: one says the members
could be one entity and are kept apart, the other says they could never be one. Its
`basis` names the shared target or mechanism and counts the unrelated folds that reach
it. The pairwise convergence view in `schema/schema.sql` finds such pairs by query; a
group states the curated set and says what the count is.

A group is deliberately thinner than an entity. It has no facets, no producer rows and no
required citations, and `basis` says in one line why the members are listed together. The
list is definite: `scripts/check.py` fails on a member that is not an entity, a repeated
member, or a group with no members. An entity may sit in several groups, and groups do not
nest; a larger family lists the entities directly.

A group is not a facet. A facet is a controlled-vocabulary term applied to an entity with
evidence. No facet term collects the 13 cone-snail entities, because the grouping is by
producer and the producer is not a facet (`docs/facets.md`).

Nor is a group a parent term. Where a set of entities is exactly what one facet term
already collects, or what a term and the terms below it collect, the vocabulary says it
and no group is made: the seven sodium-channel entities are `mt.nav`, and the seventeen
ribosome-directed ones are `mt.ribosome` with its children. A group earns its place when
the set cuts across the vocabulary, as the sarcin/ricin loop attackers cut across five
protein folds.

## Biosynthetic genes: the evidence behind a boundary

`biosynthetic_gene` is the small-molecule counterpart of the protein family or fold rows.

| column | meaning |
|---|---|
| `entity_id`, `ncbi_taxid` | the entity and one of its producers; the pair must exist in `producer` |
| `gene` | the gene, or a named set of paralogues assayed together |
| `enzyme_family` | curated label for the enzyme family, such as `CYP87A` or `CYP87N` |
| `pathway_step` | curated label for the step, such as `sterol side-chain cleavage` |
| `evidence` | `heterologous_or_in_vitro`, `knockdown_or_knockout`, `expression_correlation` or `sequence_inference` |
| `note`, `ref_id` | what was shown, and where |

It is keyed on the producer because convergence lives there: two producers of one
compound can reach it through different enzyme families, and an entity-level field could
not say so. `enzyme_family` and `pathway_step` are labels that act as join keys, as
`homology.fold` does, so they have to be spelled the same way each time.

## What the checks and views do

- `check.py` fails on a gene row whose producer is not recorded for that entity, and on an
  unknown reference.
- `check.py` also prints a note for any entity whose producers use different enzyme
  families at the same step. That is a review list, not a failure, because where to draw
  an entity boundary is a judgement.
- `v_group_steps` gives the enzyme family used at each step by each member of each group.
  `v_step_divergence` keeps the steps where members differ. The Groups page shows both.

## The worked case: cardenolides

The lumped `cardenolide` entity held a milkweed and two foxglove producers, and
`reconcile.py` read the spread as "patchy / HGT signature". The gene rows show a different
picture at the committed step, sterol side-chain cleavage to pregnenolone.

| entity | producers | enzyme at the step |
|---|---|---|
| `cardenolide_digitalis` | *Digitalis purpurea*, *D. lanata* | CYP87A (DlCYP87A4, DpCYP87A106) |
| `cardenolide_erysimum` | *Erysimum cheiranthoides* | CYP87A (EcCYP87A126) |
| `cardenolide_apocynaceae` | *Periploca sepium*, *Calotropis procera* | CYP87N |
| `cardenolide_unresolved` | *Asclepias syriaca* | not characterised in the cited sources |

`cardenolide_unresolved` is a deliberate placeholder: it records a producer whose origin
cannot yet be placed, and it holds the class-level target-side rows (insect
Na+/K+-ATPase substitutions) that the cited studies did not tie to one producer. Move
*Asclepias* out once a source characterises its entry enzyme.

*Digitalis* and *Erysimum* use the same subfamily and are still separate entities. The
subfamily is widespread in plants that make no cardenolides, and the cited sources do not
show that the two lineages recruited it in one event. Merge them if a source does. The
group `cardenolides` lists all four, and `v_step_divergence` shows that the members differ
at exactly one recorded step.
