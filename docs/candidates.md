# Candidate entities

Things identified as worth an entity but not built. The triggers in the first section also
live inside the descriptions of the entities that raised them, which is right for
provenance — a trigger belongs next to the boundary it would revisit — but means there is
nowhere else to see what is outstanding. This file is that view. Entries here are claims
about what is worth doing, not catalog data; nothing in it is cited the way `data/` is, and
anything that graduates gets its evidence checked from scratch.

Graduated so far: plant latex and fruit proteases (`papain_family_protease`), mastoparan,
cassava and chaya as producers on `cyanogenic_glucoside_plant`, the solenopsins, and the sea
anemone type 1 and 2 sodium-channel toxins. Three of those five came from the trigger table
below rather than from the open list, which is why the table now comes first: a trigger was
written down at the moment a boundary decision exposed the need for it, so it already has a
reason to exist and a place to go.

## Triggers recorded in the data

Each is written into an entity or group description, which stays the authoritative
statement. Re-derived from `data/` on 2026-12-18.

| Trigger | Recorded in | What it would do |
|---|---|---|
| Sea anemone type 3 toxins | `anemone_natx`, `nav_site3_gating` | A fourth structure at neurotoxin receptor site 3, unrelated to type 1. *Anemonia viridis* makes both, so this adds an entity rather than a producer row. |
| Halocin S14 | `halocins` | A third halocin family, from *Halobacterium salinarum* ETD5, whose sequence resembles a truncated archaeal Mn-superoxide dismutase — a housekeeping enzyme apparently recruited as a bacteriocin. Archaea stands at three entities. |
| ω- and κ-atracotoxins | `atracotoxin_delta` | Separate families from the same funnel-web venoms; the ω- forms block insect Ca<sub>V</sub> channels. |
| A *Drypetes* producer | `mustard_oil_bomb` | Glucosinolates arose a second time in Putranjivaceae. A producer there splits the entity in two. |
| An Oedemeridae pathway | `cantharidin` | No biosynthetic gene is characterised in false blister beetles. Any committed-step enzyme would make the Meloidae/Oedemeridae boundary testable for the first time. |
| A *Triatoma* producer | `redulysin` | Trialysin is the salivary pore-former of blood-feeding triatomines — a related protein in a different deployment, acting on a host rather than prey. Adding it splits the entity. |
| Streptomycin, spectinomycin | `aminoglycoside` | Aminocyclitols of separate origin, built from myo-inositol-1-phosphate rather than 2-deoxystreptamine. Deliberately out of scope, not overlooked. |

## Candidates not recorded in the data

**Annelid venom.** No annelid appears anywhere in the catalog — the phylum is simply
absent. Nereistoxin is the obvious entry: a small sulfur compound from *Lumbrineris*,
active on the nicotinic acetylcholine receptor, and the template for the commercial
insecticide cartap. `mt.nachr` already exists. Confirm the producer and mechanism
literature before committing; this has not been checked.

**Centipede venom.** *Scolopendra*, the SLPTX families. The obvious remaining arthropod
venom. Large and well sampled, but the families are numerous and poorly characterised
functionally, so the risk is many entities with thin mechanism rows.

**Bombardier beetle spray.** *Brachinus* and relatives: benzoquinones generated on demand
from hydroquinone and hydrogen peroxide in a reaction chamber. Arguably a
`binary_defences` member, though the apparatus is more of the story than the molecule,
which may make it a poor fit for a catalog whose unit is the molecule.

**Tubercidin.** A nucleoside analogue, raised alongside puromycin and never followed up.

## Where the catalog is thin

Entities by producer clade, as a way of finding candidates the lists above miss — this is
how the solenopsins and the annelid gap were found. Counted 2026-12-18: Bacteria 39,
Viridiplantae 15, Arthropoda 15, Mollusca 15, Fungi 10, Chordata 8, **Archaea 3**, Sar 2,
Porifera 2, **Cnidaria 2**. No annelids, nematodes, platyhelminths or echinoderms at all,
and no virus or phage as a producer. Archaea is the thinnest well-defined gap with a
trigger already pointing into it.

## Loose threads on existing entities

- **Plant β-glucosidase fold row.** The enzyme that releases cyanide from a cyanogenic
  glucoside is a GH1, as is the myrosinase already recorded on `mustard_oil_bomb` under
  IPR001360. If that holds, the two plant members of `binary_defences` are relatives at both
  ends, precursor and activator, not just at the CYP79 entry step. Needs one source.
  `check.py` enforces one fold label per accession, so adding it means relabelling the
  existing myrosinase row to plain "glycoside hydrolase family 1".
- **Papers cited but not read in full**, each the sole support for something:
  Motojima et al. 2021 on the millipede lipocalin lyase (`cyanogenesis_millipede`);
  Amino et al. 2002 on trialysin (`redulysin`, title only);
  Lü et al. 2016 on HMG-CoA reductase, deliberately left out of `cantharidin` entirely.
- **`cardenolide_unresolved`**, whose entry enzyme is still uncharacterised — see
  `analysis.md`, case 3.
- **Counts in prose go stale.** Figures have had to be corrected after drifting more than
  once: the entity count in the distribution bullet, the fold counts in the converged-target
  bullet, the `pore_formers` basis ("six unrelated folds" after it had seven), and the
  entity-target pair denominator. Each was a number written once and then outgrown. Worth
  considering whether `build_site.py` should compute the group fold counts into the group
  pages, so the site is the authority and prose stops asserting arithmetic.
- **Facet evidence is not qualified in the data.** See the closing section of `facets.md`:
  a facet's `ref_id` says where a claim came from, not how strongly it is held or in what
  system. Two facets have had to be withdrawn or repointed for asserting more than their
  source supported.
