# Analysis pipelines: why the catalog will need its own

Note recorded 2026-12-14, after a run of entity-boundary decisions.

## The pattern

Nearly every entity boundary in this catalog rests on a phylogeny or a domain assignment
published in somebody else's paper. The boundary question is always the same — do these
producers reach this molecule by one route or several? — and the answer always comes from
a tree the catalog cannot inspect, drawn from an alignment it does not hold, by a method
it does not record.

That has been good enough so far because the published trees agreed, or because one of
them was clearly better supported. It stops being good enough in four situations, all of
which have now happened:

1. **The sources disagree and the catalog has to pick.** Scorpion sodium- and
   potassium-channel toxins are recorded as independent origins on the strength of one
   phylogenomic paper; an older paper argues for a common ancestor, and a book chapter
   arguing the other side could not be read at all. The split is live in the data and the
   evidence behind it is one tree in one figure.
2. **The resolution the catalog needs is finer than the resolution a public database
   offers.** InterPro gives one accession for secreted phospholipase A2 across the elapid
   group I and viperid group IIA entities, so `homology.csv` cannot express a split that
   `check.py` would otherwise be able to test. The honeybee group III enzyme has no
   confirmable InterPro accession at all and is recorded against an NCBI conserved-domain
   model instead. Seventeen fold rows now carry a note explaining why no accession could
   be assigned.
3. **The paper reports the answer but not in a form that can be read off.** The
   *Asclepias* cardenolide entity is still `cardenolide_unresolved` because the relevant
   gene identifiers appear in a figure legend and the clade they fall in could not be
   determined from the text. One sequence alignment would settle it.
4. **The decisive reaction has not been identified in any producer, so the boundary
   question cannot be posed at all.** Cantharidin is made by Meloidae and present in
   Oedemeridae, which looks like a split candidate until you ask what the committed step
   is. Labelling puts the fifteen-carbon farnesol and methyl farnesoate into the
   ten-carbon product, so five carbons are lost, and the cyclisation-then-degradation
   route that would account for them is explicitly a hypothesis. Every gene with
   functional evidence in Meloidae sits in the mevalonate or juvenile-hormone pathway,
   shared with every insect; for Oedemeridae there is no pathway data at all. This is a
   different failure from the three above. There, a published answer existed and the
   catalog could not resolve, reach or read it. Here no answer exists anywhere, and no
   alignment or tree the catalog could build would supply one — only enzymology would. It
   is worth recording because a pipeline should be able to tell these cases apart and say
   so, rather than reporting an unresolved boundary as if more sequence data would fix it.

## What a pipeline would have to do

The common need is the ability to **rebuild the evidence behind a boundary rather than
cite it**:

- Fetch the sequences a boundary rests on, from accessions already in the catalog's notes.
- Align them and build a tree with a recorded method, so the result is reproducible and
  the catalog can say what it did rather than whose figure it trusted.
- Place a query sequence in that tree — which is all that is needed for *Asclepias*, and
  for the `caffeine` group's claim of at least six independent origins of SABATH-type
  methyltransferase recruitment.
- Assign domains locally (HMM search against Pfam or a profile set) where InterPro's
  resolution is too coarse or its API will not return entry-level data.

A boundary settled this way could then be recorded as evidence in its own right, the way
`biosynthetic_gene` records a committed step, instead of living only in prose.

## What this would unblock now

- The eight entities with two or more de novo producers and neither a fold row nor a gene
  row: capsaicin, erythromycin, kirromycin, natamycin, nisin, saxitoxin, thiostrepton,
  vancomycin. For each, "one entity" is currently an untested assertion.
- Saxitoxin specifically, whose pan-domain claim rests on a dinoflagellate and a
  cyanobacterium — the same shape of problem the cardenolides had.
- The two `sequence_inference` gene rows, the weakest evidence class in
  `biosynthetic_gene`.
- `cardenolide_unresolved`, as above.

## Infrastructure this will run into

Observed while building the entries above, and worth knowing before designing anything:

- NCBI E-utilities and the Open Tree API are not reachable from every environment the
  catalog is edited in. `scripts/build_tree.py` already has to be run where they are.
- The InterPro API returns entry counts but not entry accessions through some routes.
- Crossref and Europe PMC are not always reachable either, so DOI verification cannot be
  assumed.

A pipeline should therefore keep its network steps separate and cacheable, in the way
`build_tree.py` and `fill_gtdb.py` already are, rather than assuming live lookups.
