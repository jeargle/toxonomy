# Facets

Eight axes, all describing the molecule; producer lineage is recorded separately (see
below). Every entity may take more than one value on
any axis, so all of them are many-to-many (`entity_facet`). Terms carry a GO, ChEBI
or InterPro accession wherever a public term exists; `external_source = 'local'`
marks a term minted here because no public one covers it.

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

Three terms are defined but no entity uses them yet (`nucleic acid`, `mRNA`, `ribosomal
protection`). They are kept because they are general categories the scheme plainly needs;
`scripts/check.py` reports the count as a note.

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
