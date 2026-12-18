# Facets

Eight axes, all describing the molecule; producer lineage is recorded separately (see
below). Every entity may take more than one value on
any axis, so all of them are many-to-many (`entity_facet`). Terms carry a GO, ChEBI
or InterPro accession wherever a public term exists; `external_source = 'local'`
marks a term minted here because no public one covers it.

## Parent terms

A term may name a parent of the same facet in `parent_id`, so the vocabulary of each
facet is a forest rather than a flat list. The reason is that the terms are recorded at
the resolution the evidence supports, which leaves many of them with one entity each:
six separate sites on the ribosome, five of them held by a single entity, are one
target when the question is which machine is attacked. `parent_id` lets that question
be asked without coarsening the terms the evidence actually supports.

A parent is an ordinary term, not a container: an entity may be assigned to it when the
finer site is unknown. `scripts/check.py` fails on a parent that is undefined, that
sits in another facet, or that closes a cycle, and counts a parent as used when any
term below it is used. The website shows the chain above a term and the roll-up count
below it. The current parents are all in `molecular_target`; the column is open to
every facet and empty elsewhere until a need shows.

Each term has at most one parent, so the vocabulary is a tree and not a lattice. Where
two groupings compete, the one recorded is the one that answers the question the
catalog is for: the rRNA sites sit under `ribosome`, the machine they attack, and not
under `nucleic acid`, the chemistry they are made of.

| Facet | Question it answers | Example values |
|---|---|---|
| `chemical_nature` | What kind of molecule is it? | protein, RiPP, non-ribosomal peptide, polyketide, terpenoid, alkaloid, aminoglycoside, steroid glycoside, disulfide-rich peptide, isothiocyanate, nucleic acid |
| `molecular_target` | What does it attack? | sarcin/ricin loop, decoding centre, helix 69, tRNA anticodon loop, eEF2 diphthamide, EF-Tu, membrane bilayer, ergosterol, phosphatidylethanolamine head group, lipid II, penicillin-binding protein, beta-tubulin, voltage-gated sodium channel, Na+/K+-ATPase, TRPV1 channel, TRPA1 channel, nicotinic acetylcholine receptor, voltage-gated calcium channel, NMDA receptor, double-stranded DNA, messenger RNA, RNA polymerase II, NAD+ pool |
| `mode_of_action` | How does it act? | rRNA N-glycosylase, endoribonuclease, mono-ADP-ribosyltransferase, stoichiometric binding, host-factor-assisted, abortive infection, pore formation, phospholipase, NAD+ glycohydrolase, ion channel block, ion channel activation, gating modification, covalent enzyme inactivation, microtubule stabilisation, RNA interference |
| `delivery` | How does it reach the target? | diffusible, type VI secretion, contact-dependent inhibition, receptor-mediated import, intracellular, symbiont-borne, injected, extracellular vesicle, constitutive in tissue |
| `self_protection` | How does the producer survive it? | immunity protein, target modification, target replacement, drug modification, efflux, ribosomal protection, repair, latency, none required |
| `antagonist_relation` | Who is it aimed at? | competitor, phage, predator, prey, parasite, host, herbivore, non-specific |
| `mobility_context` | Where is it encoded? | chromosomal core, defence island, plasmid, prophage, ICE, virus-like element, biosynthetic gene cluster |
| `distribution_pattern` | How is it distributed on the species tree? | patchy/HGT signature, lineage-restricted, pan-domain |

`distribution_pattern` is an assertion from the literature, not a measurement.
`scripts/reconcile.py` computes the pattern from the producer rows (single record, patchy,
lineage-restricted, pan-domain) and the website flags a pan-domain assertion the rows do
not support. There is no `vertical` term: congruence with the species tree is what
`lineage-restricted` means here, and nothing computes a separate class for it.

One term is defined but neither used nor covered by a term below it (`ribosomal
protection`). It is kept because it is a general category the scheme plainly needs;
`scripts/check.py` reports the count as a note. The eleven parent terms added with
`parent_id` carry no entity of their own and are not counted here, because each is used
through its children.

## Axes deliberately excluded

**Producer lineage.** Recorded in full on `producer` — NCBI taxid, domain, lineage
note, and whether the organism makes the molecule de novo or only carries it
(sequestered, symbiont-derived, horizontally acquired) — and compared against the species
tree by `scripts/reconcile.py`, but never used to group entities. A toxin is treated as a
character to be mapped onto the species tree; grouping by producer would presuppose what
the catalog sets out to test. The cost is visible in the seed data: partitioning the sarcin/ricin-loop attackers by producer separates
ricin from Shiga toxin, which share a protein fold, and groups ricin with unrelated plant
lectins, which do not.

**Defense versus offense.** The same molecule is defensive for the producer and
offensive from the recipient's side, and VapC20 — which cleaves the sarcin/ricin loop
of its own ribosome — satisfies neither label. `antagonist_relation` captures what the
distinction was reaching for without the contradiction.

## Why homology and immunity are separate tables

`homology.fold` records what the toxin *is* (its protein family or fold); the facets record what it *does*. Rows
where these disagree are the convergence catalog. `immunity.immunity_fold` is recorded
separately again so that the toxin fold and the immunity fold can be compared: since
toxin and immunity genes evolve as a linked pair, similar toxin folds flanked by
unrelated immunity folds is evidence of convergence rather than common descent. No
public database records that pairing as a field.

## Provenance, not just production

`producer.provenance` separates making a toxin from carrying it: `de_novo`,
`sequestered`, `symbiont_derived`, `horizontally_acquired`, `ambiguous`. A pufferfish
and a *Spiroplasma*-protected fly both "have" a toxin that their own genome does not
encode, and an origin question asked of the wrong taxon has no answer.

## What a facet's citation vouches for

`entity_facet.ref_id` says where a claim came from. It does not say how strongly the
claim is held, or in what system it was shown, and twice now a facet has asserted more
than its source supported.

The delta-atracotoxin `ar.predator` row first cited a pharmacology review that describes
the toxins' action on sodium channels and never argues a defensive role against
predators. The solenopsin `ma.signal_mimicry` row asserted a mechanism that its source's
own data complicates: solenopsin A is said to resemble 3-oxo-C12-homoserine lactone,
which is the *las* signal, while the rescue experiment implicates *rhl*, so structure and
function point at different circuits. That study is also anti-infective drug discovery in
a human opportunistic pathogen rather than anything a fire ant meets, and unrelated
long-chain amphiphiles inhibit acyl-homoserine-lactone signalling at high concentrations.

Both failed the same way: a mechanism taken from a paper's framing rather than from its
results. The practice that follows is to leave a facet uncited rather than point it at a
reference that does not carry it, to drop a facet whose mechanism is proposed rather than
shown, and to put the reservations in the entity description and the susceptibility note.

That practice has a gap. The reservations live in prose, so they are invisible to a
query. Anything filtering on `mt.quorum_sensing` gets solenopsin back with no signal that
the only evidence is in vitro in a system with no ecological connection to the producer.
`susceptibility` already carries an `evidence` enum for exactly this
(`purified_target`, `cell_or_organism`, `observational`, `sequence_inference`);
`entity_facet` carries nothing equivalent. Giving it one, or a narrower flag for facets
whose support is in vitro only, would make the qualification queryable instead of
editorial. Not implemented, and worth doing only if a third case turns up — two is a
pattern, not yet a cost.
