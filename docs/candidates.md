# Candidate entities

Things identified as worth an entity but not built. Until now these lived inside the
descriptions of the entities that raised them, which is right for provenance — a trigger
belongs next to the boundary it would revisit — but means there has been nowhere to see
what is outstanding. This file is that view. Entries here are claims about what is worth
doing, not catalog data; nothing in it is cited the way `data/` is, and anything that
graduates gets its evidence checked from scratch.

## Triggers already recorded in the data

Each of these is written into an entity or group description, which stays the
authoritative statement. The point of repeating them here is that they are invisible
otherwise.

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

**Plant latex and fruit proteases.** Papain (*Carica papaya*), bromelain (*Ananas comosus*),
ficin (*Ficus*), actinidin (*Actinidia*). Konno et al. 2004 (*Plant J* 37:370–378,
[10.1046/j.1365-313x.2003.01968.x](https://doi.org/10.1046/j.1365-313x.2003.01968.x)) is a
clean causal test rather than a correlation: papaya leaves are toxic to several caterpillar
species, washing the latex off removes the toxicity, painting the leaves with E-64 — an
inhibitor specific to cysteine proteases — removes it too, and purified papain, ficin and
bromelain are each toxic on their own. That is the strongest defensive evidence of anything
on this list.

Two reasons it is worth building. It would probably be **one** entity, not several: if these
proteases are all papain-family (clan CA, family C1A) then the catalog's split criterion
keeps them together, which would be a useful counterweight to a run of additions that mostly
came out as convergences. Worth confirming rather than assuming — the family assignment needs
a source, and Konno et al. do not make it. And latex is a damage-activated delivery system,
so this touches `binary_defences` and `sp.compartment`: a protease stored in laticifers under
pressure, released when something cuts the leaf. Whether it belongs in that group depends on
whether the activating step is separation alone or something enzymatic.

**Centipede venom.** *Scolopendra*, the SLPTX families. The obvious remaining arthropod
venom. Large and well sampled, but the families are numerous and poorly characterised
functionally, so the risk is many entities with thin mechanism rows.

**Bombardier beetle spray.** *Brachinus* and relatives: benzoquinones generated on demand from
hydroquinone and hydrogen peroxide in a reaction chamber. Arguably a `binary_defences` member,
though the apparatus is more of the story than the molecule, which may make it a poor fit for a
catalog whose unit is the molecule.

**Fire ant solenopsins.** *Solenopsis* piperidine alkaloids. Would be the catalog's first
arthropod-made alkaloid — every alkaloid currently here comes from a plant, a microbe or a
vertebrate.

**Mastoparan.** Wasp venom peptide, amphipathic and α-helical. Would be an eighth fold in
`pore_formers` and a direct convergence partner for melittin, which reaches the same toroidal
pore from a different peptide.

**Cassava.** *Manihot esculenta* as a producer on `cyanogenic_glucoside_plant`. The most
important cyanogenic crop in the world and conspicuously absent; left out only because no
paper on it had been read at the time.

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
