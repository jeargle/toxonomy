# Candidate entities

Things identified as worth an entity but not built. Until now these lived inside the
descriptions of the entities that raised them, which is right for provenance — a trigger
belongs next to the boundary it would revisit — but means there has been nowhere to see
what is outstanding. This file is that view. Entries here are claims about what is worth
doing, not catalog data; nothing in it is cited the way `data/` is, and anything that
graduates gets its evidence checked from scratch.

Graduated since this file was written: plant latex and fruit proteases (`papain_family_protease`),
mastoparan, cassava as a producer on `cyanogenic_glucoside_plant`, and chaya alongside it,
which had not been on the list at all.

## Triggers already recorded in the data

Each of these is written into an entity or group description, which stays the
authoritative statement. The point of repeating them here is that they are invisible
otherwise. Re-derived from `data/` on 2026-12-17.

| Trigger | Recorded in | What it would do |
|---|---|---|
| A *Drypetes* producer | `mustard_oil_bomb` | Glucosinolates arose a second time in Putranjivaceae. A producer there splits the entity in two. |
| An Oedemeridae pathway | `cantharidin` | No biosynthetic gene is characterised in false blister beetles. Any committed-step enzyme would make the Meloidae/Oedemeridae boundary testable for the first time. |
| A *Triatoma* producer | `redulysin` | Trialysin is the salivary pore-former of blood-feeding triatomines — a related protein in a different deployment, acting on a host rather than prey. Adding it splits the entity. |
| Halocin S14 | `halocins` | A third halocin family, from *Halobacterium salinarum* ETD5, whose sequence resembles a truncated archaeal Mn-superoxide dismutase. |
| Sea anemone type 1 and 2 toxins | `nav_site3_gating` | A third lineage at neurotoxin receptor site 3, beside the scorpion α-toxins and the spider δ-atracotoxins. |
| ω- and κ-atracotoxins | `atracotoxin_delta` | Separate families from the same funnel-web venoms; the ω- forms block insect Ca<sub>V</sub> channels. |
| Streptomycin, spectinomycin | `aminoglycoside` | Aminocyclitols of separate origin, built from myo-inositol-1-phosphate rather than 2-deoxystreptamine. Deliberately out of scope, not overlooked. |

## Candidates not recorded anywhere yet

**Fire ant solenopsins.** *Solenopsis* piperidine alkaloids, the bulk of fire ant venom.
The clearest structural gap left: the catalog holds eight `cn.alkaloid` entities —
tetrodotoxin, saxitoxin, batrachotoxin, capsaicin, taxine, puromycin and the two
caffeines — and not one has an arthropod producer. Every alkaloid here comes from a plant,
a bacterium, a dinoflagellate or a vertebrate. Likely to turn out a second `cantharidin`:
the compounds are well characterised and the defensive and antimicrobial uses are
documented, but the biosynthesis is not, so the committed step would again be unavailable.
Worth checking before starting whether any pathway work has landed.

**Centipede venom.** *Scolopendra*, the SLPTX families. The obvious remaining arthropod
venom. Large and well sampled, but the families are numerous and poorly characterised
functionally, so the risk is many entities with thin mechanism rows.

**Bombardier beetle spray.** *Brachinus* and relatives: benzoquinones generated on demand from
hydroquinone and hydrogen peroxide in a reaction chamber. Arguably a `binary_defences` member,
though the apparatus is more of the story than the molecule, which may make it a poor fit for a
catalog whose unit is the molecule.

**Tubercidin.** A nucleoside analogue, raised alongside puromycin and never followed up.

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
- **Counts in prose go stale.** Four figures have had to be corrected after drifting: the
  number of entities in the distribution bullet, the fold counts in the converged-target
  bullet, the `pore_formers` basis ("six unrelated folds" after it had seven), and the
  entity-target pair denominator. Each was a number written once and then outgrown. Worth
  considering whether `build_site.py` should compute the group fold counts into the group
  pages, so the site is the authority and prose stops asserting arithmetic.
